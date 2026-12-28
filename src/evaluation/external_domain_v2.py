"""Đánh giá ngoài miền bản v2 (task 6.2 v2): đưa ảnh Mendeley về cùng điều kiện lưu ảnh với DurianLDD, và đo chiều ngược.

Các hàm thuần dữ liệu, notebook `17_external_durian_v2.ipynb` lo phần chạy mô hình. Mọi quy tắc của v1 (ánh xạ lớp, số ảnh, tiền xử lý,
dò trùng, reference, bộ chọn) đọc từ `configs/external_durian.yaml` qua `external_domain.load_settings`, không định nghĩa lại.

Hai phép đo:

- **A, chiều xuôi.** Model train trên DurianLDD đo trên ảnh Mendeley ở hai điều kiện: `original` (đúng đường đọc ảnh của v1) và `matched`
  (`original` rồi nén JPEG với chất lượng và lấy mẫu màu như ảnh DurianLDD). Hiệu `matched − original` của cùng một hệ trên cùng ảnh
  cho biết riêng phần khác biệt do cách lưu ảnh.
- **B, chiều ngược.** Train trên Mendeley (4 lớp chung, ảnh `matched`, split theo nhóm trùng của 6.2b), đo trên validation DurianLDD.

Quy ước nhãn giống v1: mọi nhãn và dự đoán được đưa về chỉ số trong 5 lớp DurianLDD. Dự đoán vào lớp không có ở bộ đang đo tính là sai.
Lớp của model chiều ngược không map được sang DurianLDD (chỉ có ở model 6 lớp của 6.2b) được gán chỉ số `len(classes)` ("vắng mặt").
"""

from __future__ import annotations

import io
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Mapping, Sequence

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image

from src.data import splits
from src.evaluation import external_domain as X
from src.evaluation import replication as P
from src.evaluation.intervals import per_class_recall_wilson

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = "configs/external_durian_v2.yaml"
CONDITIONS = ("original", "matched")
SUBSAMPLING = {"4:4:4": 0, "4:2:2": 1, "4:2:0": 2}
ABSENT = "<vắng mặt>"

# Bảng lượng tử độ sáng chuẩn của IJG (libjpeg), thứ tự hàng. Chất lượng Q nhân bảng này với hệ số 5000/Q (Q < 50) hoặc 200 − 2Q.
_IJG_LUMA = np.array([
    16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62,
    18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99,
], dtype=np.float64)


def _resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


# --- Cấu hình -------------------------------------------------------------------------------------------------------------------------------


def load_settings(path: str | Path = SETTINGS_PATH, classes: Sequence[str] | None = None) -> dict[str, Any]:
    """Đọc config v2, kèm config v1 ở khóa `base`, và từ chối cấu hình không nhất quán."""
    settings = yaml.safe_load(_resolve(path).read_text(encoding="utf-8"))
    if settings.get("task") != "6.2-v2":
        raise ValueError("external_durian_v2.yaml phải có task: '6.2-v2'.")
    base = X.load_settings(settings["base_config"], classes=classes)
    settings["base"] = base

    matched = settings["matched"]
    if int(matched["image_size"]) < 32 or not 1 <= int(matched["jpeg_quality"]) <= 100:
        raise ValueError("matched.image_size hoặc matched.jpeg_quality không hợp lệ.")
    if matched["subsampling"] not in SUBSAMPLING:
        raise ValueError(f"matched.subsampling phải là một trong {sorted(SUBSAMPLING)}.")
    if int(matched["max_quality_gap"]) < 0 or int(matched["profile_images"]) < 10:
        raise ValueError("matched.max_quality_gap hoặc matched.profile_images không hợp lệ.")

    forward = settings["forward"]
    if not forward["conditions"] or not set(forward["conditions"]) <= set(CONDITIONS) or forward["conditions"][0] != "original":
        raise ValueError(f"forward.conditions phải bắt đầu bằng 'original' và chỉ gồm {CONDITIONS}.")
    if not set(forward["retrained_arms"]) <= set(X.THREE_SEED_ARMS) or X.BASE_ARM not in forward["retrained_arms"] or not forward["seeds"]:
        raise ValueError(f"forward.retrained_arms phải gồm {X.BASE_ARM!r} và chỉ các nhánh {X.THREE_SEED_ARMS}; forward.seeds không được rỗng.")

    reverse = settings["reverse"]
    class_map = base["external"]["class_map"]
    unknown = [name for name in reverse["classes"] if class_map.get(name) is None]
    if unknown:
        raise ValueError(f"reverse.classes chỉ được gồm lớp map được sang DurianLDD, có thêm {unknown}.")
    if len(set(reverse["classes"])) != len(reverse["classes"]) or len(reverse["classes"]) < 2:
        raise ValueError("reverse.classes phải có ít nhất hai lớp, không trùng.")
    if reverse["arm"] != X.BASE_ARM or not reverse["seeds"]:
        raise ValueError(f"reverse.arm phải là {X.BASE_ARM!r} (cùng nhánh với mốc chiều xuôi), reverse.seeds không được rỗng.")
    prefix = str(reverse["name_prefix"])
    if not prefix or prefix == "rep_":
        raise ValueError("reverse.name_prefix không được rỗng và không được trùng tiền tố 'rep_' của 6.2b.")
    if not set(reverse["replication_classes"]) >= set(reverse["classes"]):
        raise ValueError("reverse.replication_classes phải chứa mọi lớp của reverse.classes.")

    stats = settings["statistics"]
    if stats["k"] <= 0 or stats["bootstrap_resamples"] < 100:
        raise ValueError("statistics có giá trị không hợp lệ.")
    return settings


# --- Điều kiện lưu ảnh: đo và tái tạo -------------------------------------------------------------------------------------------------------


def estimate_jpeg_quality(image: Image.Image) -> int | None:
    """Chất lượng JPEG kiểu IJG (1 đến 100) khớp nhất với bảng lượng tử độ sáng của ảnh. Ảnh không phải JPEG thì trả None.

    So bảng đã sắp xếp nên không phụ thuộc thứ tự lưu bảng (hàng hay zigzag). Ảnh lưu bằng bảng tự chọn (không phải IJG) cho số gần đúng.
    """
    tables = getattr(image, "quantization", None)
    if not tables:
        return None
    luma = np.sort(np.asarray(tables[0], dtype=np.float64))
    best_quality, best_error = None, float("inf")
    for quality in range(1, 101):
        scale = 5000.0 / quality if quality < 50 else 200.0 - 2.0 * quality
        table = np.sort(np.clip(np.floor((_IJG_LUMA * scale + 50.0) / 100.0), 1, 255))
        error = float(np.abs(table - luma).mean())
        if error < best_error:
            best_quality, best_error = quality, error
    return best_quality


def _subsampling_name(image: Image.Image) -> str | None:
    try:
        from PIL import JpegImagePlugin

        code = JpegImagePlugin.get_sampling(image)
    except Exception:  # noqa: BLE001  (ảnh không phải JPEG hoặc Pillow cũ)
        return None
    return {value: key for key, value in SUBSAMPLING.items()}.get(code)


def jpeg_profile(paths: Sequence[str | Path]) -> pd.DataFrame:
    """Một dòng mỗi ảnh: kích thước, chất lượng JPEG ước lượng, lấy mẫu màu và cỡ file (KB)."""
    rows = []
    for path in paths:
        with Image.open(path) as image:
            rows.append({"path": str(path), "width": image.width, "height": image.height, "quality": estimate_jpeg_quality(image),
                         "subsampling": _subsampling_name(image), "kb": Path(path).stat().st_size / 1024})
    return pd.DataFrame(rows, columns=["path", "width", "height", "quality", "subsampling", "kb"])


def profile_summary(frame: pd.DataFrame, source: str) -> dict[str, Any]:
    """Tóm tắt `jpeg_profile`: giá trị phổ biến nhất của kích thước, chất lượng, lấy mẫu màu, và tỉ lệ ảnh theo giá trị đó."""
    def mode(column: str) -> tuple[Any, float]:
        counts = frame[column].value_counts(dropna=False)
        return counts.index[0], float(counts.iloc[0] / len(frame))

    size = frame["width"].astype(str) + "×" + frame["height"].astype(str)
    size_mode, size_share = size.value_counts().index[0], float(size.value_counts().iloc[0] / len(frame))
    quality, quality_share = mode("quality")
    quality = None if pd.isna(quality) else int(quality)
    subsampling, subsampling_share = mode("subsampling")
    subsampling = None if pd.isna(subsampling) else str(subsampling)
    return {"source": source, "images": int(len(frame)), "size": str(size_mode), "size_share": size_share, "quality": quality,
            "quality_share": quality_share, "subsampling": subsampling, "subsampling_share": subsampling_share, "kb_mean": float(frame["kb"].mean())}


def check_matched_profile(durian: Mapping[str, Any], matched: Mapping[str, Any]) -> None:
    """Dừng nếu điều kiện đo được của DurianLDD lệch điều kiện đã khóa trong config (kích thước, lấy mẫu màu, chất lượng quá `max_quality_gap`)."""
    expected_size = f"{int(matched['image_size'])}×{int(matched['image_size'])}"
    problems = []
    if durian["size"] != expected_size:
        problems.append(f"kích thước phổ biến {durian['size']}, config ghi {expected_size}")
    if durian["subsampling"] != matched["subsampling"]:
        problems.append(f"lấy mẫu màu {durian['subsampling']}, config ghi {matched['subsampling']}")
    if durian["quality"] is None or abs(int(durian["quality"]) - int(matched["jpeg_quality"])) > int(matched["max_quality_gap"]):
        problems.append(f"chất lượng JPEG {durian['quality']}, config ghi {matched['jpeg_quality']} (lệch tối đa {matched['max_quality_gap']})")
    if problems:
        raise ValueError("Điều kiện ảnh DurianLDD đo được khác config v2: " + "; ".join(problems) + ". Không chỉnh config theo kết quả: ghi bản sửa trong docs.")


def _to_pil(image: torch.Tensor) -> Image.Image:
    if image.dtype != torch.uint8 or image.ndim != 3 or image.shape[0] != 3:
        raise ValueError("Cần ảnh uint8 dạng 3×H×W.")
    return Image.fromarray(image.permute(1, 2, 0).contiguous().numpy(), mode="RGB")


def encode_jpeg(image: torch.Tensor, quality: int, subsampling: str) -> bytes:
    """Byte JPEG của ảnh uint8 3×H×W, bảng lượng tử chuẩn IJG ở `quality`, lấy mẫu màu `subsampling`."""
    buffer = io.BytesIO()
    _to_pil(image).save(buffer, format="JPEG", quality=int(quality), subsampling=SUBSAMPLING[subsampling], optimize=False)
    return buffer.getvalue()


def jpeg_roundtrip(image: torch.Tensor, quality: int, subsampling: str) -> torch.Tensor:
    """Nén rồi giải nén một ảnh uint8 3×H×W, trả lại uint8 cùng cỡ."""
    with Image.open(io.BytesIO(encode_jpeg(image, quality, subsampling))) as decoded:
        array = np.asarray(decoded.convert("RGB"))
    return torch.from_numpy(array.copy()).permute(2, 0, 1).contiguous()


def match_images(images: torch.Tensor, matched: Mapping[str, Any], workers: int = 1) -> torch.Tensor:
    """Ảnh `matched` từ ảnh `original` (N×3×H×W uint8, đã ở đúng cỡ): nén JPEG như ảnh DurianLDD rồi giải nén."""
    size = int(matched["image_size"])
    if images.ndim != 4 or tuple(images.shape[-2:]) != (size, size):
        raise ValueError(f"Ảnh phải là N×3×{size}×{size} (đã qua đường đọc ảnh của v1) trước khi nén.")
    quality, subsampling = int(matched["jpeg_quality"]), str(matched["subsampling"])
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return torch.stack(list(pool.map(lambda image: jpeg_roundtrip(image, quality, subsampling), images)))


class CachedImages:
    """Cùng giao diện `ExternalImageCache` (labels, paths, classes, get, release) với một dãy ảnh có sẵn. Dùng cho ảnh `matched`."""

    def __init__(self, images: torch.Tensor, labels: np.ndarray, paths: Sequence[str], classes: Sequence[str]) -> None:
        if len(images) != len(labels) or len(labels) != len(paths):
            raise ValueError("Số ảnh, nhãn và đường dẫn phải bằng nhau.")
        self.images = images
        self.labels = np.asarray(labels, dtype=np.int64)
        self.paths = list(paths)
        self.classes = list(classes)

    def __len__(self) -> int:
        return len(self.labels)

    def get(self, condition: str) -> torch.Tensor:
        if condition != "clean":
            raise KeyError(f"Chỉ có ảnh `clean` của điều kiện này, không có {condition!r}.")
        return self.images

    def release(self, condition: str) -> None:
        return None


def matched_cache(original: Any, matched: Mapping[str, Any], workers: int = 1) -> CachedImages:
    """Bản `matched` của một cache ảnh `original` (cùng nhãn, cùng thứ tự)."""
    return CachedImages(match_images(original.get("clean"), matched, workers), original.labels, original.paths, original.classes)


# --- Chiều ngược: manifest và ảnh đã đưa về cùng điều kiện ----------------------------------------------------------------------------------


def reverse_manifest(settings: Mapping[str, Any]) -> pd.DataFrame:
    """Manifest chiều ngược: các dòng của manifest 6.2b thuộc 4 lớp chung, giữ nguyên split và group_id. Đọc qua kiểm sha256 của 6.2b."""
    folder = _resolve(settings["reverse"]["source_manifest"])
    with manifest_env(folder):
        frame = pd.concat([splits.get_split("train"), splits.get_split("val")], ignore_index=True)
        test = pd.read_csv(folder / "split_manifest.csv")
    test = test[test["split"] == "test"]
    frame = pd.concat([frame, test], ignore_index=True)
    keep = frame[frame["class_name"].isin(settings["reverse"]["classes"])].copy()
    keep = keep.sort_values(["split", "image_path"]).reset_index(drop=True)
    return keep[["image_path", "class_name", "group_id", "split"]]


def write_reverse_manifest(settings: Mapping[str, Any], commit: str = "") -> tuple[Path, Path]:
    """Ghi manifest chiều ngược (cùng dạng manifest DurianLDD, kèm sha256) vào `reverse.manifest_dir`."""
    frame = reverse_manifest(settings)
    source = _resolve(settings["reverse"]["source_manifest"])
    source_meta = json.loads((source / "split_meta.json").read_text(encoding="utf-8"))
    meta = {"task": "6.2-v2", "dataset": settings["base"]["external"]["doi"],
            "method": "Giữ các dòng của manifests/replication thuộc reverse.classes, không chia lại (giữ split và group_id của 6.2b).",
            "classes": list(settings["reverse"]["classes"]), "source_manifest_sha256": source_meta["manifest_sha256"], "commit": commit}
    return P.write_manifest(frame, settings["reverse"]["manifest_dir"], meta)


@contextmanager
def manifest_env(folder: str | Path | None) -> Iterator[None]:
    """Trỏ `SPLIT_MANIFEST_DIR` sang `folder` trong khối `with`, rồi trả lại giá trị cũ. `None` là dùng split DurianLDD."""
    key = splits.MANIFEST_DIR_ENV
    previous = os.environ.get(key)
    if folder is None:
        os.environ.pop(key, None)
    else:
        os.environ[key] = str(folder)
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


def write_matched_copies(source_root: str | Path, frame: pd.DataFrame, target_root: str | Path, matched: Mapping[str, Any],
                         preprocess: Mapping[str, Any], workers: int = 1) -> int:
    """Ghi bản `matched` của từng ảnh trong `frame` (cột `image_path`) vào `target_root`, cùng đường dẫn tương đối.

    Mỗi ảnh đi qua đúng đường đọc ảnh của v1 (xoay EXIF, cắt giữa, resize về `image_size`) rồi lưu một lần thành JPEG với chất lượng và lấy mẫu màu
    đã khóa. Lưu một lần là đúng điều kiện của ảnh DurianLDD trên đĩa (đọc vào là giải nén một lần), không nén hai lần.
    """
    source_root, target_root = Path(source_root), Path(target_root)
    size, quality, subsampling = int(matched["image_size"]), int(matched["jpeg_quality"]), str(matched["subsampling"])

    def one(relative: str) -> None:
        image = X.load_image(source_root / relative, size, bool(preprocess.get("exif_transpose", True)), bool(preprocess.get("center_crop_square", True)))
        target = target_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encode_jpeg(image, quality, subsampling))

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        list(pool.map(one, frame["image_path"]))
    return int(len(frame))


def reverse_pipeline_override(settings: Mapping[str, Any], image_root: str | Path | None = None) -> dict[str, Any]:
    """Phần của configs/pipeline.yaml phải đổi để train chiều ngược: thư mục ảnh `matched`, 4 lớp chung, số ảnh train, val theo manifest."""
    folder = _resolve(settings["reverse"]["manifest_dir"])
    meta = json.loads((folder / "split_meta.json").read_text(encoding="utf-8"))
    classes = list(settings["reverse"]["classes"])
    if list(meta["classes"]) != classes:
        raise ValueError(f"Manifest chiều ngược có lớp {meta['classes']}, config ghi {classes}. Ghi lại manifest bằng write_reverse_manifest.")
    root = str(image_root or settings["reverse"]["image_root"])
    return {"image_root": root, "dataset_root": root, "classes": classes, "num_classes": len(classes),
            "expected_train_count": int(meta["split_counts"]["train"]), "expected_val_count": int(meta["split_counts"]["val"])}


# --- Đưa nhãn về hệ lớp DurianLDD -----------------------------------------------------------------------------------------------------------


def label_lookup(source_classes: Sequence[str], class_map: Mapping[str, str | None], durian_classes: Sequence[str]) -> np.ndarray:
    """Bảng tra chỉ số: lớp thứ i của `source_classes` sang chỉ số DurianLDD. Lớp không map được nhận `len(durian_classes)` (vắng mặt)."""
    absent = len(durian_classes)
    return np.array([durian_classes.index(class_map[name]) if class_map.get(name) is not None else absent for name in source_classes], dtype=np.int64)


def to_durian(indices: np.ndarray, lookup: np.ndarray) -> np.ndarray:
    """Đổi dự đoán hay nhãn từ hệ lớp nguồn sang hệ lớp DurianLDD bằng bảng `label_lookup`."""
    indices = np.asarray(indices, dtype=np.int64)
    if indices.size and (indices.min() < 0 or indices.max() >= len(lookup)):
        raise ValueError("Chỉ số lớp ngoài bảng tra.")
    return lookup[indices]


def scoring_classes(durian_classes: Sequence[str]) -> list[str]:
    """Hệ lớp để chấm: 5 lớp DurianLDD và một lớp 'vắng mặt' cho dự đoán không map được (chỉ model 6 lớp của 6.2b có)."""
    return [*durian_classes, ABSENT]


# --- Thước đo ---------------------------------------------------------------------------------------------------------------------------------


def health_split(labels: np.ndarray, predictions: np.ndarray, healthy: int) -> dict[str, float]:
    """Tách lỗi thành hai tầng: phân biệt lá khỏe với lá bệnh, và gọi đúng tên bệnh.

    - `healthy_recall`, `healthy_precision`: lớp lá khỏe.
    - `disease_called_healthy`: tỉ lệ ảnh bệnh bị đoán là lá khỏe.
    - `disease_type_accuracy`: trong số ảnh bệnh không bị đoán là lá khỏe, tỉ lệ gọi đúng tên bệnh.
    """
    labels, predictions = np.asarray(labels, dtype=np.int64), np.asarray(predictions, dtype=np.int64)
    is_healthy, said_healthy = labels == healthy, predictions == healthy
    diseased = ~is_healthy
    called_disease = diseased & ~said_healthy
    return {
        "healthy_recall": float((is_healthy & said_healthy).sum() / max(1, is_healthy.sum())),
        "healthy_precision": float((is_healthy & said_healthy).sum() / max(1, said_healthy.sum())),
        "disease_called_healthy": float((diseased & said_healthy).sum() / max(1, diseased.sum())),
        "disease_type_accuracy": float((predictions[called_disease] == labels[called_disease]).mean()) if called_disease.any() else float("nan"),
    }


def score_row(labels: np.ndarray, predictions: np.ndarray, classes: Sequence[str], present: Sequence[int], healthy: int) -> dict[str, float]:
    """`external_domain.summarize` cộng `health_split` cho một hệ."""
    return {**X.summarize(labels, predictions, classes, present), **health_split(labels, predictions, healthy)}


def bootstrap_indices(count: int, settings: Mapping[str, Any]) -> np.ndarray:
    """Chỉ số bootstrap theo ảnh (R × N), cùng một bộ cho mọi hệ đo trên cùng ảnh, nên mọi hiệu đều ghép cặp."""
    stats = settings["statistics"]
    rng = np.random.default_rng(int(stats["bootstrap_seed"]))
    return rng.integers(0, int(count), size=(int(stats["bootstrap_resamples"]), int(count)))


def condition_deltas(labels: np.ndarray, predictions: Mapping[tuple[str, str, int], np.ndarray], classes: Sequence[str], present: Sequence[int],
                     indices: np.ndarray) -> pd.DataFrame:
    """Hiệu macro F1 `matched − original` của từng hệ (cùng model, cùng seed, cùng ảnh), khoảng bootstrap 95% ghép theo ảnh.

    Khóa của `predictions` là (condition, system, seed).
    """
    samples = X.bootstrap_samples(labels, predictions, len(classes), present, indices)
    point = {key: float(X.present_macro_f1(labels, value, len(classes), present)[0]) for key, value in predictions.items()}
    rows = []
    for (condition, system, seed) in predictions:
        if condition != "matched" or ("original", system, seed) not in predictions:
            continue
        base = ("original", system, seed)
        row = X.paired_rows(base, [(condition, system, seed)], point, samples)[0]
        rows.append({"system": system, "seed": seed, "original_f1": row["base_f1"], "matched_f1": row["system_f1"], "delta": row["delta"],
                     "low": row["low"], "high": row["high"], "kết luận": row["kết luận"]})
    return pd.DataFrame(rows, columns=["system", "seed", "original_f1", "matched_f1", "delta", "low", "high", "kết luận"])


def seed_mean(frame: pd.DataFrame, value: str, by: Sequence[str]) -> pd.DataFrame:
    """Trung bình và SD theo seed của cột `value` (SD = 0 khi chỉ có một seed)."""
    grouped = frame.groupby(list(by))[value]
    out = grouped.agg(["mean", "count"]).rename(columns={"mean": f"{value}_mean", "count": "seeds"})
    out[f"{value}_sd"] = grouped.std(ddof=1).fillna(0.0)
    return out.reset_index()


def direction_table(rows: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    """Bảng so hai chiều: mỗi dòng là một hướng (train ở đâu, đo ở đâu), điểm trong miền, ngoài miền và khoảng cách."""
    frame = pd.DataFrame(list(rows))
    frame["gap"] = frame["in_domain_f1"] - frame["cross_f1"]
    return frame


def class_tables(labels: np.ndarray, predictions: Mapping[tuple, np.ndarray], classes: Sequence[str], present: Sequence[int],
                 key_names: Sequence[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Recall từng lớp có mặt kèm khoảng Wilson 95%, và ma trận nhầm lẫn dạng dài (nhãn thật có mặt × mọi lớp dự đoán), cùng cách tính với v1.

    Khóa của `predictions` là tuple, đặt tên cột theo `key_names`. Dùng được với dạng `plot_confusion` của v1 khi `key_names` là (model, system, seed).
    """
    recall_rows, confusion_rows = [], []
    for key, value in predictions.items():
        names = dict(zip(key_names, key))
        table = per_class_recall_wilson(labels, value, classes)
        recall_rows += [{**names, "class": classes[c], **table[classes[c]]} for c in present]
        matrix = X._confusions(labels, value, len(classes))[0]
        for c in present:
            total = matrix[c].sum()
            confusion_rows += [{**names, "true": classes[c], "pred": classes[j], "count": int(matrix[c, j]),
                                "share": float(matrix[c, j] / total) if total else float("nan")} for j in range(len(classes))]
    return pd.DataFrame(recall_rows), pd.DataFrame(confusion_rows)
