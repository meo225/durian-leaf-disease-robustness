"""Đánh giá ngoài miền trên bộ lá sầu riêng Việt Nam của Mendeley (task 6.2). Các hàm thuần dữ liệu, notebook 17 lo phần chạy mô hình.

Bộ ngoài chỉ để đo: không fine-tune, không hiệu chỉnh bộ chọn, không chọn gì bằng bộ này. Chỉ giữ lớp map được sang 5 lớp DurianLDD.
Đặc tả và kỳ vọng đăng ký trước ở `docs/task-6.2-external-durian.md`, tham số khóa ở `configs/external_durian.yaml`.

Quy ước: nhãn là chỉ số trong đủ 5 lớp DurianLDD (thứ tự `configs/pipeline.yaml`), nên đầu ra của model khớp trực tiếp. Bộ ngoài không có
ảnh của mọi lớp, nên thước đo chính là macro F1 trên các lớp **có mặt** (`present`). Dự đoán rơi vào lớp vắng mặt vẫn tính là sai (giảm recall
của lớp thật) và được báo riêng ở `absent_share`. Không che logit của lớp vắng mặt: làm vậy là dùng thông tin về hệ nhãn của bộ ngoài.
"""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image, ImageOps
from torchvision import transforms

from src.data.quality_audit import IMAGE_EXTENSIONS, dhash, flip_horizontal
from src.data.transforms import ConditionalResize
from src.evaluation import seed_summary as S
from src.evaluation.control_compare import verdict
from src.evaluation.intervals import per_class_recall_wilson
from src.evaluation.robustness_v2 import prediction_entropy
from src.selector.calibrate import KEEP, CalibrationTable, assign_selector, gather_predictions

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = "configs/external_durian.yaml"
REFERENCE, SIDE_CHECK, RETRAINED = "reference_v1", "side_check", "retrained"
THREE_SEED_ARMS = ("baseline", "degradation", "trivialaugment")
SINGLE_SEED_ARMS = ("trivialaugment_geometric", "degradation_leave_group")
BASE_ARM = "baseline"
ORACLE = "oracle_action"


def _resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


# --- Cấu hình -------------------------------------------------------------------------------------------------------------------------------


def normalize_class(name: str) -> str:
    """Khóa so khớp tên lớp: chữ thường, chỉ giữ chữ và số, bỏ tiền tố `leaf`. `Leaf_Algal`, `leaf algal` và `Algal` cho cùng khóa."""
    key = re.sub(r"[^a-z0-9]", "", str(name).lower())
    return key[4:] if key.startswith("leaf") and len(key) > 4 else key


def load_settings(path: str | Path = SETTINGS_PATH, classes: Sequence[str] | None = None) -> dict[str, Any]:
    """Đọc `configs/external_durian.yaml` và từ chối cấu hình lệch quy tắc: lớp đích ngoài DurianLDD, mốc trong miền khác validation, thống kê sai."""
    settings = yaml.safe_load(_resolve(path).read_text(encoding="utf-8"))
    if classes is None:
        classes = yaml.safe_load((ROOT / "configs/pipeline.yaml").read_text(encoding="utf-8"))["classes"]
    external = settings["external"]
    class_map = dict(external["class_map"])
    unknown = sorted({target for target in class_map.values() if target is not None} - set(classes))
    if unknown:
        raise ValueError(f"class_map trỏ tới lớp không có trong DurianLDD: {unknown}.")
    kept = [source for source, target in class_map.items() if target is not None]
    if len(kept) < 2:
        raise ValueError("Cần ít nhất hai lớp map được để có macro F1.")
    targets = [class_map[source] for source in kept]
    if len(set(targets)) != len(targets):
        raise ValueError("Hai lớp ngoài map vào cùng một lớp DurianLDD. Gộp lớp phải ghi thành bản sửa trong docs.")
    keys = [normalize_class(source) for source in class_map]
    if len(set(keys)) != len(keys):
        raise ValueError("Hai tên lớp ngoài trùng khóa sau chuẩn hóa.")
    if set(external["expected_counts"]) != set(class_map):
        raise ValueError("expected_counts phải có đúng các lớp của class_map.")
    if not set(external.get("sensitivity_drop") or ()) <= set(kept):
        raise ValueError("sensitivity_drop chỉ được gồm lớp map được.")
    if settings.get("in_domain_split") != "val":
        raise PermissionError(f"Mốc trong miền chỉ dùng validation, config ghi {settings.get('in_domain_split')!r}. Test để dành cho P6.1.")
    stats = settings["statistics"]
    if stats["k"] <= 0 or stats["bootstrap_resamples"] < 100:
        raise ValueError("statistics có giá trị không hợp lệ.")
    return settings


def present_indices(settings: Mapping[str, Any], classes: Sequence[str], drop: Sequence[str] = ()) -> list[int]:
    """Chỉ số (trong `classes`) của các lớp DurianLDD có ảnh ở bộ ngoài, bỏ các lớp ngoài trong `drop`."""
    class_map = settings["external"]["class_map"]
    targets = {target for source, target in class_map.items() if target is not None and source not in set(drop)}
    return [index for index, name in enumerate(classes) if name in targets]


# --- Tìm và đọc bộ ngoài --------------------------------------------------------------------------------------------------------------------


def _class_folders(root: Path, by_key: Mapping[str, str]) -> list[Path]:
    """Thư mục lớp của bộ ngoài dưới `root`. Hai bố cục: thư mục lớp nằm ngay dưới `root`, hoặc `root` chia split (bản v4 có train, val,
    test) và mỗi split chứa thư mục lớp. Bố cục chia split thì gộp mọi split, vì bộ ngoài chỉ để đo, số ảnh khóa là tổng các split."""
    def subdirs(path: Path) -> list[Path]:
        return sorted(child for child in path.iterdir() if child.is_dir())

    direct = [folder for folder in subdirs(root) if normalize_class(folder.name) in by_key]
    if {normalize_class(folder.name) for folder in direct} >= set(by_key):
        return direct
    nested = [folder for split in subdirs(root) if normalize_class(split.name) not in by_key
              for folder in subdirs(split) if normalize_class(folder.name) in by_key]
    # Cần ít nhất hai split, để thư mục chỉ bọc một bộ không chia split (Kaggle giải nén lồng) không thành ứng viên trùng.
    if len({folder.parent for folder in nested}) >= 2 and {normalize_class(folder.name) for folder in nested} >= set(by_key):
        return nested
    return direct


def list_images(root: str | Path, settings: Mapping[str, Any], classes: Sequence[str]) -> pd.DataFrame:
    """Mỗi ảnh một dòng: đường dẫn tương đối, lớp ngoài (tên trong config), lớp DurianLDD (hoặc None) và nhãn (chỉ số, -1 nếu bị loại).
    Nếu bộ ngoài chia split thì đường dẫn tương đối bắt đầu bằng tên split, ví dụ `train/Leaf_Algal/x.jpg`."""
    root = Path(root)
    by_key = {normalize_class(source): source for source in settings["external"]["class_map"]}
    rows = []
    for folder in _class_folders(root, by_key):
        source = by_key[normalize_class(folder.name)]
        target = settings["external"]["class_map"][source]
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS):
            rows.append({"path": path.relative_to(root).as_posix(), "source_class": source, "target": target,
                         "label": list(classes).index(target) if target is not None else -1})
    return pd.DataFrame(rows, columns=["path", "source_class", "target", "label"])


def count_table(frame: pd.DataFrame, settings: Mapping[str, Any]) -> pd.DataFrame:
    """Số ảnh tìm thấy so với số khóa trong config, theo lớp ngoài."""
    expected = settings["external"]["expected_counts"]
    found = frame["source_class"].value_counts() if not frame.empty else pd.Series(dtype=int)
    rows = [{"source_class": source, "target": settings["external"]["class_map"][source], "expected": int(count), "found": int(found.get(source, 0))}
            for source, count in expected.items()]
    table = pd.DataFrame(rows)
    table["ok"] = table["expected"] == table["found"]
    return table


def check_counts(frame: pd.DataFrame, settings: Mapping[str, Any]) -> pd.DataFrame:
    """Dừng nếu số ảnh lệch bản phát hành đã khóa. Tổng trùng một bộ bị loại (AI-Driven, Ten durian diseases) thì nói rõ."""
    table = count_table(frame, settings)
    if not table["ok"].all():
        total = int(table["found"].sum())
        excluded = [item["name"] for item in settings.get("excluded_sources", []) if int(item["images"]) == total]
        hint = f" Tổng {total} ảnh trùng bộ không được dùng: {excluded}." if excluded else ""
        raise ValueError("Số ảnh lệch bản phát hành đã khóa trong config:\n" + table.to_string(index=False) + hint
                         + "\nKiểm tra lại dataset input. Nếu đúng là bản khác thì sửa config và ghi lý do vào docs trước khi chạy.")
    return table


def find_dataset_root(search_root: str | Path, settings: Mapping[str, Any], classes: Sequence[str]) -> Path:
    """Thư mục chứa đủ thư mục lớp của bộ ngoài (trực tiếp, hoặc qua các thư mục split) và khớp số ảnh đã khóa. Kaggle có thể giải nén hai
    lần nên có thể có nhiều ứng viên. Mỗi split riêng cũng là ứng viên nhưng lệch số ảnh, nên chỉ thư mục gộp đủ split được chọn."""
    search_root = Path(search_root)
    by_key = {normalize_class(source): source for source in settings["external"]["class_map"]}
    candidates = []
    for directory in [search_root, *sorted(path for path in search_root.rglob("*") if path.is_dir())]:
        if {normalize_class(folder.name) for folder in _class_folders(directory, by_key)} >= set(by_key):
            candidates.append(directory)
    if not candidates:
        raise FileNotFoundError(f"Không thấy thư mục nào chứa đủ các lớp {sorted(settings['external']['class_map'])} trong {search_root}.")
    reports = []
    for directory in candidates:
        table = count_table(list_images(directory, settings, classes), settings)
        if table["ok"].all():
            return directory
        reports.append(f"{directory}: {dict(zip(table['source_class'], table['found']))}")
    raise ValueError("Có thư mục đủ lớp nhưng số ảnh lệch config:\n" + "\n".join(reports))


def load_image(path: str | Path, image_size: int, exif_transpose: bool = True, center_crop_square: bool = True) -> torch.Tensor:
    """Ảnh uint8 3×H×W: xoay theo EXIF, cắt giữa thành vuông, rồi `ConditionalResize` như ảnh DurianLDD. Ảnh đã vuông đúng cỡ thì không đổi."""
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image) if exif_transpose else image
        rgb = image.convert("RGB")
    if center_crop_square and rgb.width != rgb.height:
        side = min(rgb.size)
        left, top = (rgb.width - side) // 2, (rgb.height - side) // 2
        rgb = rgb.crop((left, top, left + side, top + side))
    tensor = transforms.ToTensor()(ConditionalResize(int(image_size))(rgb))
    return torch.round(tensor * 255).to(torch.uint8)


class ExternalImageCache:
    """Ảnh ngoài miền uint8 N×3×H×W, cùng giao diện `ImageCache` (labels, paths, classes, get, release) để `selector.calibrate.collect` dùng được.

    Chỉ có một "điều kiện" là `clean`: ảnh ngoài để nguyên, không thêm suy giảm nào.
    """

    def __init__(self, frame: pd.DataFrame, root: str | Path, pipeline_cfg: Mapping[str, Any], preprocess: Mapping[str, Any], workers: int = 1) -> None:
        if frame.empty or (frame["label"] < 0).any():
            raise ValueError("Cần ít nhất một ảnh và mọi ảnh phải có nhãn hợp lệ (đã bỏ lớp không map được).")
        root = Path(root)
        size = int(pipeline_cfg["image_size"])

        def read(relative: str) -> torch.Tensor:
            return load_image(root / relative, size, bool(preprocess.get("exif_transpose", True)), bool(preprocess.get("center_crop_square", True)))

        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            self.images = torch.stack(list(pool.map(read, frame["path"])))
        self.labels = frame["label"].to_numpy(dtype=np.int64)
        self.paths = list(frame["path"])
        self.classes = list(pipeline_cfg["classes"])

    def __len__(self) -> int:
        return len(self.labels)

    def get(self, condition: str) -> torch.Tensor:
        if condition != "clean":
            raise KeyError(f"Bộ ngoài chỉ có ảnh nguyên bản (`clean`), không có điều kiện {condition!r}.")
        return self.images

    def release(self, condition: str) -> None:
        return None


# --- Trùng ảnh với DurianLDD ----------------------------------------------------------------------------------------------------------------


def image_hashes(paths: Sequence[str | Path], workers: int = 1) -> np.ndarray:
    """dHash 64 bit của từng ảnh như đọc từ file (cùng hàm và cách đọc với kiểm tra dữ liệu), dạng uint64."""

    def one(path: str | Path) -> int:
        with Image.open(path) as image:
            return dhash(image.convert("RGB"))

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return np.array(list(pool.map(one, paths)), dtype=np.uint64)


def _popcount(values: np.ndarray) -> np.ndarray:
    values = np.ascontiguousarray(values, dtype=np.uint64)
    if hasattr(np, "bitwise_count"):  # numpy 2.0 trở lên
        return np.bitwise_count(values)
    return np.unpackbits(values.view(np.uint8).reshape(*values.shape, 8), axis=-1).sum(axis=-1)


def near_duplicates(external: np.ndarray, inventory: pd.DataFrame, max_hamming: int) -> pd.DataFrame:
    """Cặp (ảnh ngoài, ảnh DurianLDD) có khoảng cách dHash không quá `max_hamming`, so với cả bản gốc và bản lật ngang của ảnh DurianLDD.

    `inventory` là `reports/data_quality/tables/image_inventory.csv` (cột relative_path, split, dhash, dhash_flip dạng hex). Mọi split đều được
    so, kể cả test, vì đây là kiểm tra rò rỉ chứ không phải đánh giá: chỉ đọc mã băm đã tính sẵn, không đọc ảnh test.
    """
    readable = inventory.dropna(subset=["dhash", "dhash_flip"])
    plain = np.array([int(str(value), 16) for value in readable["dhash"]], dtype=np.uint64)
    flipped = np.array([int(str(value), 16) for value in readable["dhash_flip"]], dtype=np.uint64)
    rows = []
    for index, value in enumerate(np.asarray(external, dtype=np.uint64)):
        distance = np.minimum(_popcount(plain ^ value), _popcount(flipped ^ value))
        for match in np.flatnonzero(distance <= max_hamming):
            rows.append({"external_index": index, "durian_path": readable["relative_path"].iloc[match], "durian_split": readable["split"].iloc[match],
                         "hamming": int(distance[match])})
    return pd.DataFrame(rows, columns=["external_index", "durian_path", "durian_split", "hamming"])


# --- Thước đo trên lớp có mặt ---------------------------------------------------------------------------------------------------------------


def _confusions(labels: np.ndarray, predictions: np.ndarray, num_classes: int) -> np.ndarray:
    """Ma trận nhầm lẫn của từng hàng dự đoán: R × K × K (hàng nhãn thật, cột dự đoán)."""
    predictions = np.atleast_2d(predictions)
    count = predictions.shape[0]
    offset = np.arange(count)[:, None] * num_classes * num_classes
    index = offset + np.asarray(labels, dtype=np.int64)[None, :] * num_classes + predictions.astype(np.int64)
    return np.bincount(index.ravel(), minlength=count * num_classes * num_classes).reshape(count, num_classes, num_classes)


def present_macro_f1(labels: np.ndarray, predictions: np.ndarray, num_classes: int, present: Sequence[int]) -> np.ndarray:
    """Macro F1 trên các lớp có mặt, cho từng hàng của `predictions` (R × N, hoặc một dãy N). Cùng định nghĩa với
    `f1_score(labels=present, average="macro", zero_division=0)`: dự đoán vào lớp vắng mặt là âm tính giả của lớp thật, lớp vắng mặt không có phiếu."""
    matrix = _confusions(labels, predictions, num_classes).astype(np.float64)
    tp = np.diagonal(matrix, axis1=1, axis2=2)
    fp = matrix.sum(axis=1) - tp
    fn = matrix.sum(axis=2) - tp
    denominator = 2 * tp + fp + fn
    f1 = np.divide(2 * tp, denominator, out=np.zeros_like(tp), where=denominator > 0)
    return f1[:, list(present)].mean(axis=1)


def summarize(labels: np.ndarray, predictions: np.ndarray, classes: Sequence[str], present: Sequence[int]) -> dict[str, float]:
    """Macro F1 và balanced accuracy trên lớp có mặt, accuracy, tỉ lệ dự đoán vào lớp vắng mặt và entropy lớp dự đoán (chia log số lớp)."""
    labels, predictions = np.asarray(labels, dtype=np.int64), np.asarray(predictions, dtype=np.int64)
    if not set(np.unique(labels)) <= set(present):
        raise ValueError("Có nhãn ngoài các lớp có mặt.")
    recalls = [float((predictions[labels == c] == c).mean()) for c in present if (labels == c).any()]
    return {
        "macro_f1": float(present_macro_f1(labels, predictions, len(classes), present)[0]),
        "balanced_accuracy": float(np.mean(recalls)),
        "accuracy": float((labels == predictions).mean()),
        "absent_share": float((~np.isin(predictions, list(present))).mean()),
        "pred_entropy": prediction_entropy(predictions, len(classes)),
        "images": int(len(labels)),
    }


def bootstrap_samples(labels: np.ndarray, predictions: Mapping[Any, np.ndarray], num_classes: int, present: Sequence[int], indices: np.ndarray) -> dict[Any, np.ndarray]:
    """Macro F1 trên lớp có mặt ở từng mẫu bootstrap theo ảnh, cùng chỉ số `indices` (R × N) cho mọi hệ nên mọi hiệu đều ghép cặp."""
    keys = list(predictions)
    stacked = np.stack([np.asarray(predictions[key], dtype=np.int64) for key in keys])
    samples = np.stack([present_macro_f1(labels[chosen], stacked[:, chosen], num_classes, present) for chosen in indices])
    return {key: samples[:, position] for position, key in enumerate(keys)}


def paired_rows(base: Any, others: Sequence[Any], point: Mapping[Any, float], samples: Mapping[Any, np.ndarray]) -> list[dict[str, Any]]:
    """Hiệu từng hệ trừ `base`, khoảng bootstrap 95% ghép theo ảnh và kết luận theo khoảng."""
    rows = []
    for key in others:
        delta = samples[key] - samples[base]
        low, high = (float(value) for value in np.quantile(delta, [0.025, 0.975]))
        value = float(point[key] - point[base])
        rows.append({"system": key, "base": base, "system_f1": float(point[key]), "base_f1": float(point[base]), "delta": value, "low": low, "high": high,
                     "kết luận": verdict(value, low, high)})
    return rows


# --- Các hệ trên reference đóng băng --------------------------------------------------------------------------------------------------------


def reference_systems(table: CalibrationTable, selector: Any, present: Sequence[int]) -> dict[str, np.ndarray]:
    """Dự đoán (N) trên ảnh nguyên bản của: không xử lý, bộ chọn đã khóa, từng hành động cố định và cận oracle theo hành động.

    Oracle chọn bằng nhãn một hành động cố định tốt nhất cho cả bộ (theo macro F1 lớp có mặt), nên không triển khai được, chỉ để so.
    """
    if table.conditions != ["clean"]:
        raise ValueError("Bảng của bộ ngoài chỉ được có điều kiện `clean`.")
    systems = {"none": table.predictions[0, 0], "selector": gather_predictions(table, assign_selector(table, selector))[0]}
    systems.update({f"action:{name}": table.predictions[index, 0] for index, name in enumerate(table.actions) if name != KEEP})
    scores = present_macro_f1(table.labels, table.predictions[:, 0], table.num_classes, present)
    systems[ORACLE] = table.predictions[int(scores.argmax()), 0]
    return {name: np.asarray(value, dtype=np.int64) for name, value in systems.items()}


def feature_shift(in_domain: np.ndarray, external: np.ndarray, names: Sequence[str]) -> pd.DataFrame:
    """Phân vị 10, 50, 90 của từng đặc trưng chất lượng trên ảnh sạch DurianLDD và ảnh ngoài, kèm tỉ lệ ảnh ngoài nằm ngoài khoảng
    phân vị 1 đến 99 của DurianLDD. Thăm dò: giải thích vì sao bộ chọn kích hoạt hay không trên ảnh ngoài."""
    rows = []
    for column, name in enumerate(names):
        a, b = in_domain[:, column], external[:, column]
        low, high = np.quantile(a, [0.01, 0.99])
        row = {"feature": name}
        for label, values in (("durian", a), ("external", b)):
            row.update({f"{label}_q{q}": float(np.quantile(values, q / 100)) for q in (10, 50, 90)})
        row["external_outside_q1_q99"] = float(((b < low) | (b > high)).mean())
        rows.append(row)
    return pd.DataFrame(rows)


# --- Ghép mọi bảng --------------------------------------------------------------------------------------------------------------------------


def _key_frame(keys: Sequence[tuple[str, str, int]]) -> pd.DataFrame:
    return pd.DataFrame(list(keys), columns=["model", "system", "seed"])


def build_tables(
    labels: np.ndarray,
    classes: Sequence[str],
    present: Sequence[int],
    external: Mapping[tuple[str, str, int], np.ndarray],
    in_domain_labels: np.ndarray,
    in_domain: Mapping[tuple[str, str, int], np.ndarray],
    settings: Mapping[str, Any],
    sensitivity_present: Sequence[int],
) -> dict[str, pd.DataFrame]:
    """Mọi bảng của 6.2 từ dự đoán (độ dài N) của từng hệ.

    Khóa hệ là (model, system, seed): model là `reference_v1`, `side_check` (baseline 5.9 seed 42) hoặc `retrained`; system là `none`, `selector`,
    `action:<tên>`, `oracle_action` hay tên nhánh huấn luyện lại. `in_domain` cùng khóa, dự đoán trên validation DurianLDD sạch đã lọc về lớp có mặt.
    `sensitivity_present` là lớp có mặt khi bỏ các lớp trong `sensitivity_drop` (ảnh của các lớp bị bỏ cũng bị loại).
    """
    stats = settings["statistics"]
    k = float(stats["k"])
    num_classes = len(classes)
    keys = list(external)
    if set(in_domain) != set(keys):
        raise ValueError("Dự đoán trong miền và ngoài miền phải có cùng tập hệ.")
    for arm in THREE_SEED_ARMS:
        if len([key for key in keys if key[0] == RETRAINED and key[1] == arm]) < 2:
            raise ValueError(f"Nhánh {arm} cần ít nhất 2 seed để có SD.")
    indices = np.random.default_rng(int(stats["bootstrap_seed"])).integers(0, len(labels), size=(int(stats["bootstrap_resamples"]), len(labels)))
    keep = np.isin(labels, list(sensitivity_present))
    sens_indices = np.random.default_rng(int(stats["bootstrap_seed"])).integers(0, int(keep.sum()), size=(int(stats["bootstrap_resamples"]), int(keep.sum())))

    tables: dict[str, pd.DataFrame] = {}
    rows = []
    for key in keys:
        outside = summarize(labels, external[key], classes, present)
        inside = summarize(in_domain_labels, in_domain[key], classes, present)
        rows.append({**dict(zip(("model", "system", "seed"), key)), **outside, "in_domain_macro_f1": inside["macro_f1"],
                     "gap": inside["macro_f1"] - outside["macro_f1"],
                     "sensitivity_macro_f1": float(present_macro_f1(labels[keep], external[key][keep], num_classes, sensitivity_present)[0])})
    tables["scores"] = pd.DataFrame(rows)
    point = {key: float(row["macro_f1"]) for key, row in zip(keys, rows)}
    sens_point = {key: float(row["sensitivity_macro_f1"]) for key, row in zip(keys, rows)}
    samples = bootstrap_samples(labels, external, num_classes, present, indices)
    sens_samples = bootstrap_samples(labels[keep], {key: value[keep] for key, value in external.items()}, num_classes, sensitivity_present, sens_indices)

    # Bộ chọn, hành động cố định và oracle so với không xử lý, trên cùng nền. Kiểm tra phụ chỉ để tham khảo.
    paired = []
    for model in (REFERENCE, SIDE_CHECK):
        base = (model, "none", 42)
        others = [key for key in keys if key[0] == model and key != base]
        if base in external:
            for label, (p, s) in {"chính": (point, samples), "độ nhạy": (sens_point, sens_samples)}.items():
                paired += [{**row, "model": model, "đo trên": label} for row in paired_rows(base, others, p, s)]
    frame = pd.DataFrame(paired)
    frame["system"] = frame["system"].map(lambda key: key[1])
    frame["base"] = frame["base"].map(lambda key: key[1])
    tables["systems_vs_none"] = frame

    # Nhánh huấn luyện lại: quy tắc 2,5 SD seed (5.9), nhánh một seed lấy SD của nhánh tham chiếu (5.10).
    comparisons = []
    for label, p in {"chính": point, "độ nhạy": sens_point}.items():
        values = {arm: [p[key] for key in keys if key[0] == RETRAINED and key[1] == arm] for arm in (*THREE_SEED_ARMS, *SINGLE_SEED_ARMS)}
        frame = S.compare_arms({arm: values[arm] for arm in THREE_SEED_ARMS}, S.PAIRS_5_9, k)
        frame["pair"] = frame["a"] + " − " + frame["b"]
        comparisons.append(frame.drop(columns=["a", "b"]).assign(**{"đo trên": label}))
        for arm in SINGLE_SEED_ARMS:
            if values[arm]:
                for reference_arm in (BASE_ARM, "degradation"):
                    result = S.compare_single_to_arm(values[arm][0], values[reference_arm], k)
                    comparisons.append(pd.DataFrame([{"pair": f"{arm} − {reference_arm}", "delta": result["delta"], "pooled_sd": result["reference_sd"],
                                                      "ratio": result["ratio"], "kết luận": result["kết luận"], "đo trên": label}]))
    tables["retrained_comparison"] = pd.concat(comparisons, ignore_index=True)

    # Khoảng bootstrap theo ảnh cho trung bình seed của mỗi nhánh so với baseline (sai số lấy mẫu ảnh, tách khỏi SD seed).
    arm_samples = {arm: np.mean([samples[key] for key in keys if key[0] == RETRAINED and key[1] == arm], axis=0)
                   for arm in (*THREE_SEED_ARMS, *SINGLE_SEED_ARMS) if any(key[0] == RETRAINED and key[1] == arm for key in keys)}
    arm_point = {arm: float(np.mean([point[key] for key in keys if key[0] == RETRAINED and key[1] == arm])) for arm in arm_samples}
    tables["retrained_vs_baseline_ci"] = pd.DataFrame(paired_rows(BASE_ARM, [arm for arm in arm_samples if arm != BASE_ARM], arm_point, arm_samples))

    # Recall từng lớp có mặt, kèm khoảng Wilson 95%, và ma trận nhầm lẫn (nhãn thật có mặt × mọi lớp dự đoán).
    recall_rows, confusion_rows = [], []
    for key in keys:
        table = per_class_recall_wilson(labels, external[key], classes)
        recall_rows += [{**dict(zip(("model", "system", "seed"), key)), "class": classes[c], **table[classes[c]]} for c in present]
        matrix = _confusions(labels, external[key], num_classes)[0]
        for c in present:
            total = matrix[c].sum()
            confusion_rows += [{**dict(zip(("model", "system", "seed"), key)), "true": classes[c], "pred": classes[j], "count": int(matrix[c, j]),
                                "share": float(matrix[c, j] / total) if total else float("nan")} for j in range(num_classes)]
    tables["per_class_recall"] = pd.DataFrame(recall_rows)
    tables["confusion"] = pd.DataFrame(confusion_rows)
    return tables


# --- Ảnh chụp thực (định tính) --------------------------------------------------------------------------------------------------------------


def list_field_photos(root: str | Path, classes: Sequence[str], settings: Mapping[str, Any]) -> pd.DataFrame:
    """Ảnh chụp thực: đường dẫn và nhãn nếu ảnh nằm trong thư mục con trùng tên lớp DurianLDD (hoặc tên lớp ngoài map được), không thì để trống."""
    root = Path(root)
    names = {normalize_class(name): name for name in classes}
    names.update({normalize_class(source): target for source, target in settings["external"]["class_map"].items() if target is not None})
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS):
        parent = path.parent.name if path.parent != root else ""
        rows.append({"path": path.relative_to(root).as_posix(), "label_name": names.get(normalize_class(parent)) if parent else None})
    return pd.DataFrame(rows, columns=["path", "label_name"])


def plot_field_gallery(images: torch.Tensor, frame: pd.DataFrame, columns: Sequence[str], path: str | Path, per_row: int = 6) -> None:
    """Lưới ảnh chụp thực, dưới mỗi ảnh là nhãn (nếu có) và dự đoán của các hệ trong `columns` của `frame`."""
    import matplotlib.pyplot as plt

    count = len(images)
    rows = max(1, int(np.ceil(count / per_row)))
    figure, axes = plt.subplots(rows, per_row, figsize=(per_row * 2.6, rows * (2.6 + 0.28 * len(columns))))
    for ax in np.ravel(axes):
        ax.axis("off")
    for index, ax in enumerate(np.ravel(axes)[:count]):
        ax.imshow(images[index].permute(1, 2, 0).numpy())
        record = frame.iloc[index]
        lines = [f"nhãn: {'?' if pd.isna(record['label_name']) else record['label_name']}"] + [f"{column}: {record[column]}" for column in columns]
        ax.set_title("\n".join(lines), fontsize=6.5, loc="left")
    figure.tight_layout()
    figure.savefig(path, dpi=110)
    plt.close(figure)


def plot_confusion(confusion: pd.DataFrame, systems: Sequence[tuple[str, str, int]], path: str | Path) -> None:
    """Ma trận nhầm lẫn theo tỉ lệ hàng cho vài hệ, cạnh nhau. Hàng là lớp thật có mặt, cột là mọi lớp dự đoán."""
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(1, len(systems), figsize=(4.6 * len(systems), 4.0), squeeze=False)
    for ax, (model, system, seed) in zip(axes[0], systems):
        part = confusion[(confusion["model"] == model) & (confusion["system"] == system) & (confusion["seed"] == seed)]
        table = part.pivot(index="true", columns="pred", values="share")
        ax.imshow(table.to_numpy(), vmin=0, vmax=1, cmap="Blues")
        ax.set_xticks(range(table.shape[1]), [name.replace("_", "\n") for name in table.columns], fontsize=6)
        ax.set_yticks(range(table.shape[0]), table.index, fontsize=6)
        for (i, j), value in np.ndenumerate(table.to_numpy()):
            ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=6, color="white" if value > 0.5 else "black")
        ax.set_title(f"{model} / {system} / seed {seed}", fontsize=8)
    figure.tight_layout()
    figure.savefig(path, dpi=130)
    plt.close(figure)
