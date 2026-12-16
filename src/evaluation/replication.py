"""Kiểm chứng lại kết luận trên một bộ dữ liệu độc lập (task 6.2b). Notebook 19 lo bước 0 (dữ liệu, split), notebook 20 lo train và đo.

Đặc tả và kỳ vọng K1 đến K5 đăng ký trước ở `docs/task-6.2b-replication.md`, tham số khóa ở `configs/replication.yaml`.

Ý tưởng: mọi kết luận chính của đề tài tới giờ đều đo trên DurianLDD, với validation dùng lại nhiều lần. 6.2b train lại từ đầu trên bộ thứ hai
(nhãn gốc của bộ đó, không map lớp), giữ nguyên mọi cấu hình đã khóa trên DurianLDD, rồi xem từng kết luận có lặp lại không.

Split của bộ thứ hai nằm ở `manifests/replication/` và được đọc qua biến SPLIT_MANIFEST_DIR (`src.data.splits`), nên mọi hàm nạp ảnh,
train và đo của các task trước chạy được mà không sửa. Cổng FINAL_EVAL vẫn áp cho tập test của bộ thứ hai.
"""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import yaml
from PIL import Image
from sklearn.model_selection import StratifiedGroupKFold

from src.corruption.benchmark import ROOT
from src.data.quality_audit import IMAGE_EXTENSIONS, UnionFind, dhash, flip_horizontal
from src.data.splits import _compute_sha256
from src.evaluation import robustness_v2 as R
from src.evaluation.control_compare import bootstrap_indices
from src.evaluation.external_domain import class_folders, near_duplicates, normalize_class
from src.evaluation.intervals import spearman_with_ci

SETTINGS_PATH = "configs/replication.yaml"
REPLICATED, PARTIAL, NOT_REPLICATED, NOT_MEASURED = "lặp lại", "một phần", "không lặp lại", "không đo"
# Các cặp nhánh của K4 và K5, a − b.
ARM_PAIRS = (("trivialaugment", "baseline"), ("degradation", "baseline"), ("degradation", "trivialaugment"), ("trivialaugment_geometric", "baseline"))


def _resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def load_settings(path: str | Path = SETTINGS_PATH) -> dict[str, Any]:
    """Đọc `configs/replication.yaml` và từ chối cấu hình không nhất quán."""
    settings = yaml.safe_load(_resolve(path).read_text(encoding="utf-8"))
    if settings.get("task") != "6.2b":
        raise ValueError("replication.yaml phải có task: '6.2b'.")
    classes = list(settings["dataset"]["classes"])
    if len(set(map(normalize_class, classes))) != len(classes) or set(classes) != set(settings["dataset"]["expected_counts"]):
        raise ValueError("dataset.classes phải khác nhau sau khi chuẩn hóa và trùng khóa với expected_counts.")
    arms = list(settings["training"]["arms"])
    if not {"baseline", "degradation", "trivialaugment"} <= set(arms) or not set(arms) <= set(R.THREE_SEED_ARMS) | set(R.SINGLE_SEED_ARMS):
        raise ValueError("training.arms phải gồm baseline, degradation, trivialaugment và chỉ các nhánh của configs/controls.")
    if not settings["training"]["seeds"] or settings["reference"]["seed"] not in settings["training"]["seeds"] or settings["reference"]["arm"] not in arms:
        raise ValueError("reference phải là một nhánh và một seed có trong training.")
    if not str(settings["training"]["name_prefix"]):
        raise ValueError("training.name_prefix không được rỗng, để checkpoint không trùng tên checkpoint DurianLDD.")
    if not 0 <= float(settings["eligibility"]["max_cross_duplicate_share"]) < 1 or int(settings["eligibility"]["min_images_per_class"]) < 1:
        raise ValueError("eligibility có giá trị không hợp lệ.")
    if settings["statistics"]["bootstrap_resamples"] < 100 or settings["statistics"]["k"] <= 0:
        raise ValueError("statistics có giá trị không hợp lệ.")
    return settings


# --- Bước 0: liệt kê, dò trùng, chia split -----------------------------------------------------------------------------------------------


def list_dataset(root: str | Path, settings: Mapping[str, Any]) -> pd.DataFrame:
    """Mỗi ảnh một dòng: `image_path` (tương đối với root, dùng trong manifest), `class_name` (tên trong config) và nhãn.
    Bộ đã chia split sẵn (Mendeley v4 có train, val, test) thì gộp mọi split: split của bộ gốc bị bỏ, `make_split` chia lại theo nhóm trùng.
    Khi đó `image_path` bắt đầu bằng tên split gốc, ví dụ `train/Leaf_Algal/x.jpg`."""
    root = Path(root)
    classes = list(settings["dataset"]["classes"])
    by_key = {normalize_class(name): name for name in classes}
    rows = []
    for folder in class_folders(root, by_key):
        name = by_key[normalize_class(folder.name)]
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS):
            rows.append({"image_path": path.relative_to(root).as_posix(), "class_name": name, "label": classes.index(name)})
    return pd.DataFrame(rows, columns=["image_path", "class_name", "label"])


def count_table(frame: pd.DataFrame, settings: Mapping[str, Any]) -> pd.DataFrame:
    found = frame["class_name"].value_counts() if not frame.empty else pd.Series(dtype=int)
    table = pd.DataFrame([{"class_name": name, "expected": int(count), "found": int(found.get(name, 0))} for name, count in settings["dataset"]["expected_counts"].items()])
    table["ok"] = table["expected"] == table["found"]
    return table


def find_dataset_root(search_root: str | Path, settings: Mapping[str, Any]) -> Path:
    """Thư mục chứa đủ thư mục lớp (trực tiếp, hoặc qua các thư mục split) và khớp số ảnh đã khóa."""
    search_root = Path(search_root)
    by_key = {normalize_class(name): name for name in settings["dataset"]["classes"]}
    candidates = [d for d in [search_root, *sorted(p for p in search_root.rglob("*") if p.is_dir())]
                  if {normalize_class(folder.name) for folder in class_folders(d, by_key)} >= set(by_key)]
    if not candidates:
        raise FileNotFoundError(f"Không thấy thư mục nào chứa đủ các lớp {settings['dataset']['classes']} trong {search_root}.")
    reports = []
    for directory in candidates:
        table = count_table(list_dataset(directory, settings), settings)
        if table["ok"].all():
            return directory
        reports.append(f"{directory}: {dict(zip(table['class_name'], table['found']))}")
    raise ValueError("Có thư mục đủ lớp nhưng số ảnh lệch config:\n" + "\n".join(reports))


def hashes(root: str | Path, frame: pd.DataFrame, workers: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """dHash 64 bit của ảnh và của bản lật ngang (cùng hàm với kiểm tra dữ liệu DurianLDD), dạng uint64."""
    root = Path(root)

    def one(relative: str) -> tuple[int, int]:
        with Image.open(root / relative) as image:
            rgb = image.convert("RGB")
            return dhash(rgb), dhash(flip_horizontal(rgb))

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        pairs = list(pool.map(one, frame["image_path"]))
    plain, flipped = zip(*pairs) if pairs else ((), ())
    return np.array(plain, dtype=np.uint64), np.array(flipped, dtype=np.uint64)


def _popcount(values: np.ndarray) -> np.ndarray:
    if hasattr(np, "bitwise_count"):
        return np.bitwise_count(values)
    return np.unpackbits(np.ascontiguousarray(values, dtype=np.uint64).view(np.uint8).reshape(*values.shape, 8), axis=-1).sum(axis=-1)


def within_pairs(plain: np.ndarray, flipped: np.ndarray, max_hamming: int) -> pd.DataFrame:
    """Cặp ảnh gần trùng trong cùng bộ: khoảng cách dHash (so cả bản lật) không quá `max_hamming`."""
    rows = []
    for i in range(len(plain) - 1):
        distance = np.minimum(_popcount(plain[i + 1 :] ^ plain[i]), _popcount(flipped[i + 1 :] ^ plain[i]))
        for offset in np.flatnonzero(distance <= max_hamming):
            rows.append({"left": i, "right": int(i + 1 + offset), "hamming": int(distance[offset])})
    return pd.DataFrame(rows, columns=["left", "right", "hamming"])


def group_ids(count: int, pairs: pd.DataFrame) -> np.ndarray:
    """Mã nhóm cho từng ảnh: các ảnh nối với nhau bởi cặp gần trùng chung một nhóm, để chia split không tách chúng."""
    union = UnionFind(count)
    for left, right in zip(pairs["left"], pairs["right"]):
        union.union(int(left), int(right))
    roots = [union.find(i) for i in range(count)]
    lookup = {root: index for index, root in enumerate(dict.fromkeys(roots))}
    return np.array([lookup[root] for root in roots], dtype=np.int64)


def cross_duplicates(plain: np.ndarray, settings: Mapping[str, Any]) -> pd.DataFrame:
    """Ảnh của bộ thứ hai gần trùng với một ảnh DurianLDD bất kỳ (mọi split, chỉ đọc mã băm đã tính sẵn)."""
    inventory = pd.read_csv(_resolve(settings["audit"]["durian_inventory"]))
    return near_duplicates(plain, inventory, int(settings["audit"]["max_hamming"]))


def make_split(frame: pd.DataFrame, groups: np.ndarray, settings: Mapping[str, Any]) -> pd.Series:
    """Hai bước StratifiedGroupKFold như P2.3: một phần trong `n_splits_test` làm test, rồi một phần trong `n_splits_val` của phần còn lại làm val."""
    spec = settings["split"]
    labels = frame["label"].to_numpy()
    seed = int(spec["seed"])
    outer = StratifiedGroupKFold(n_splits=int(spec["n_splits_test"]), shuffle=True, random_state=seed)
    rest, test = next(outer.split(np.zeros(len(frame)), labels, groups))
    inner = StratifiedGroupKFold(n_splits=int(spec["n_splits_val"]), shuffle=True, random_state=seed)
    train, val = next(inner.split(np.zeros(len(rest)), labels[rest], groups[rest]))
    split = np.full(len(frame), "", dtype=object)
    split[rest[train]], split[rest[val]], split[test] = "train", "val", "test"
    return pd.Series(split, index=frame.index, name="split")


def eligibility(frame: pd.DataFrame, cross_count: int, settings: Mapping[str, Any]) -> dict[str, Any]:
    """Bộ thứ hai có dùng được không: đủ ảnh mỗi lớp (sau khi loại ảnh trùng DurianLDD) và tỉ lệ trùng với DurianLDD dưới ngưỡng."""
    rules = settings["eligibility"]
    counts = frame["class_name"].value_counts().reindex(settings["dataset"]["classes"], fill_value=0)
    share = cross_count / max(1, cross_count + len(frame))
    reasons = []
    if counts.min() < int(rules["min_images_per_class"]):
        reasons.append(f"lớp {counts.idxmin()} chỉ còn {int(counts.min())} ảnh, cần ít nhất {rules['min_images_per_class']}")
    if share > float(rules["max_cross_duplicate_share"]):
        reasons.append(f"{share:.1%} ảnh trùng gần với DurianLDD, vượt ngưỡng {float(rules['max_cross_duplicate_share']):.0%}")
    return {"eligible": not reasons, "reasons": reasons, "cross_duplicate_share": share, "min_class_count": int(counts.min()),
            "class_counts": {name: int(value) for name, value in counts.items()}}


def write_manifest(frame: pd.DataFrame, folder: str | Path, meta: Mapping[str, Any]) -> tuple[Path, Path]:
    """Ghi split_manifest.csv (image_path, class_name, group_id, split) và split_meta.json kèm sha256, cùng dạng với manifest DurianLDD."""
    folder = _resolve(folder)
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder / "split_manifest.csv"
    if set(frame["split"]) != {"train", "val", "test"}:
        raise ValueError("Manifest phải có đủ train, val, test.")
    frame[["image_path", "class_name", "group_id", "split"]].to_csv(manifest, index=False, lineterminator="\n")
    counts = frame.groupby("split").size().to_dict()
    record = {**dict(meta), "total_images": int(len(frame)), "split_counts": {k: int(v) for k, v in counts.items()},
              "split_class_distribution": {split: {k: int(v) for k, v in part["class_name"].value_counts().sort_index().items()} for split, part in frame.groupby("split")},
              "manifest_sha256": _compute_sha256(manifest)}
    meta_path = folder / "split_meta.json"
    meta_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest, meta_path


def pipeline_override(settings: Mapping[str, Any], manifest_dir: str | Path | None = None) -> dict[str, Any]:
    """Phần của configs/pipeline.yaml phải đổi cho bộ thứ hai: thư mục ảnh, hệ lớp và số ảnh train, val theo manifest."""
    folder = _resolve(manifest_dir or settings["split"]["manifest_dir"])
    meta = json.loads((folder / "split_meta.json").read_text(encoding="utf-8"))
    classes = list(settings["dataset"]["classes"])
    root = settings["dataset"]["image_root"]
    return {"image_root": root, "dataset_root": root, "classes": classes, "num_classes": len(classes),
            "expected_train_count": int(meta["split_counts"]["train"]), "expected_val_count": int(meta["split_counts"]["val"])}


# --- Bước 2, 3: bảng và kết luận lặp lại --------------------------------------------------------------------------------------------------


def _arm_scores(labels, runs, names, classes, indices) -> dict[int, R.FamilyScores]:
    return {seed: R.family_scores(labels, matrix, names, classes, indices) for seed, matrix in runs.items()}


def compare_arms(a: Mapping[int, R.FamilyScores], b: Mapping[int, R.FamilyScores], k: float) -> pd.DataFrame:
    """a − b theo họ. Đủ hai seed mỗi bên thì quy tắc 2,5 SD (5.9). Ít hơn thì khoảng bootstrap theo ảnh của trung bình seed."""
    if len(a) >= 2 and len(b) >= 2:
        frame = R.compare_seed_arms(a, b, k).assign(rule=f"{k} SD seed")
        frame["decisive"] = frame["kết luận"] == "vượt"
        return frame
    frame = R.paired_table(R.mean_scores(list(a.values())), R.mean_scores(list(b.values()))).assign(rule="bootstrap theo ảnh")
    frame["decisive"] = frame["kết luận"] != "chưa phân biệt được"
    return frame


def build_tables(labels: np.ndarray, names: Sequence[str], class_names: Sequence[str], reference: Mapping[str, np.ndarray],
                 retrained: Mapping[str, Mapping[int, np.ndarray]], settings: Mapping[str, Any]) -> dict[str, pd.DataFrame]:
    """Bảng của bộ thứ hai. `reference`: dự đoán của các hệ trên reference đóng băng (năm hệ của 5.11 cộng `action:<tên>`).
    `retrained`: {nhánh: {seed: ma trận}}."""
    stats = settings["statistics"]
    classes = len(class_names)
    indices = bootstrap_indices(len(labels), int(stats["bootstrap_resamples"]), int(stats["bootstrap_seed"]))
    ref_scores = {name: R.family_scores(labels, matrix, names, classes, indices) for name, matrix in reference.items()}
    tables: dict[str, pd.DataFrame] = {}
    rows = [R.condition_scores(labels, matrix, names, classes).assign(system=name, seed=settings["reference"]["seed"], model="reference") for name, matrix in reference.items()]
    rows += [R.condition_scores(labels, matrix, names, classes).assign(system=arm, seed=seed, model="retrained") for arm, runs in retrained.items() for seed, matrix in runs.items()]
    tables["condition_scores"] = pd.concat(rows, ignore_index=True)
    others = [name for name in reference if name != "none"]
    tables["systems_vs_none"] = pd.concat([R.paired_table(ref_scores[name], ref_scores["none"]).assign(system=name) for name in others], ignore_index=True)
    tables["clean_scores"] = pd.DataFrame([{"system": name, "clean_f1": R.clean_score(labels, matrix, classes)} for name, matrix in reference.items()])
    scored = {arm: _arm_scores(labels, runs, names, classes, indices) for arm, runs in retrained.items()}
    comparisons = [compare_arms(scored[a], scored[b], float(stats["k"])).assign(pair=f"{a} − {b}") for a, b in ARM_PAIRS if a in scored and b in scored]
    tables["retrained_comparison"] = pd.concat(comparisons, ignore_index=True)
    clean = R.clean_score(labels, reference["none"], classes)
    tables["family_degradation"] = pd.DataFrame({"family": ref_scores["none"].families, "degradation": clean - ref_scores["none"].point})
    return tables


def _overall(frame: pd.DataFrame) -> pd.Series:
    return frame[frame["family"] == R.ALL_FAMILIES].iloc[0]


def durian_evidence(settings: Mapping[str, Any]) -> dict[str, set[str]]:
    """Họ mà mỗi hành động của bộ chọn có bằng chứng phục hồi trên DurianLDD (4.5), lấy từ `configs/selector.yaml`."""
    config = yaml.safe_load(_resolve(settings["selector"]["config"]).read_text(encoding="utf-8"))
    return {name: set(spec.get("evidence", [])) for name, spec in config["actions"].items() if spec is not None}


def replication_table(tables: Mapping[str, pd.DataFrame], settings: Mapping[str, Any], durian_degradation: Mapping[str, float]) -> pd.DataFrame:
    """Bảng "kết luận | DurianLDD | bộ thứ hai | lặp lại / một phần / không lặp lại / không đo" cho K1 đến K5, theo quy tắc ở docs mục 4."""
    rows = []

    # K1: thứ tự độ nhạy theo họ.
    own = tables["family_degradation"].set_index("family")["degradation"].to_dict()
    shared = sorted(set(own) & set(durian_degradation))
    rho = spearman_with_ci([durian_degradation[f] for f in shared], [own[f] for f in shared], seed=int(settings["statistics"]["bootstrap_seed"]))
    k1 = REPLICATED if rho["low"] > 0 else PARTIAL if rho["rho"] > 0 else NOT_REPLICATED
    rows.append({"kỳ vọng": "K1", "kết luận": "Thứ tự độ nhạy theo họ giống DurianLDD", "DurianLDD": "độ sụt theo họ của 4.2",
                 "bộ thứ hai": f"Spearman ρ = {rho['rho']:.3f} [{rho['low']:.3f}, {rho['high']:.3f}] trên {len(shared)} họ", "kết quả": k1})

    # K2: không hành động cố định nào hơn không xử lý; hành động chỉ có lợi ở họ đã có bằng chứng trên DurianLDD.
    systems = tables["systems_vs_none"]
    actions = systems[systems["system"].str.startswith("action:")]
    evidence = durian_evidence(settings)
    overall_better = sorted(actions[(actions["family"] == R.ALL_FAMILIES) & (actions["kết luận"] == "tốt hơn")]["system"])
    gains = actions[(actions["family"] != R.ALL_FAMILIES) & (actions["kết luận"] == "tốt hơn")]
    extra = sorted(f"{row.system}/{row.family}" for row in gains.itertuples() if row.family not in evidence.get(row.system.split(":", 1)[1], set()))
    k2 = NOT_REPLICATED if overall_better else PARTIAL if extra else REPLICATED
    rows.append({"kỳ vọng": "K2", "kết luận": "Không hành động cố định nào hơn không xử lý; lợi chỉ ở cặp có bằng chứng", "DurianLDD": "4.5: 5/33 cặp, không kỹ thuật cố định nào hơn",
                 "bộ thứ hai": f"hơn trung bình: {overall_better or 'không'}; cặp có lợi ngoài bằng chứng: {extra or 'không'}", "kết quả": k2})

    # K3: bộ chọn tăng F1 trung bình 42 điều kiện và giữ F1 ảnh sạch.
    selector = _overall(systems[systems["system"] == "selector"])
    clean = tables["clean_scores"].set_index("system")["clean_f1"]
    clean_drop = float(clean["none"] - clean["selector"])
    tolerance = float(settings["statistics"]["clean_tolerance"])
    k3 = REPLICATED if selector["kết luận"] == "tốt hơn" and clean_drop <= tolerance else PARTIAL if selector["delta"] > 0 else NOT_REPLICATED
    rows.append({"kỳ vọng": "K3", "kết luận": "Bộ chọn tăng F1 trung bình và giữ F1 ảnh sạch", "DurianLDD": "5.3: +0,019 trên validation, ảnh sạch giữ nguyên",
                 "bộ thứ hai": f"Δ = {selector['delta']:+.4f} [{selector['low']:+.4f}, {selector['high']:+.4f}], ảnh sạch giảm {clean_drop:+.4f}", "kết quả": k3})

    # K4: suy giảm > TrivialAugment > baseline.
    comparison = tables["retrained_comparison"]
    needed = ["trivialaugment − baseline", "degradation − baseline", "degradation − trivialaugment"]
    overall = {pair: _overall(comparison[comparison["pair"] == pair]) for pair in needed}
    signs = all(row["delta"] > 0 for row in overall.values())
    decisive = all(bool(row["decisive"]) for row in overall.values())
    k4 = REPLICATED if signs and decisive else PARTIAL if signs else NOT_REPLICATED
    text = "; ".join(f"{pair}: {row['delta']:+.4f} ({row['kết luận']})" for pair, row in overall.items())
    rows.append({"kỳ vọng": "K4", "kết luận": "Suy giảm > TrivialAugment > baseline", "DurianLDD": "5.9: cả ba cặp vượt 2,5 SD", "bộ thứ hai": text, "kết quả": k4})

    # K5: TrivialAugment chỉ phép hình học không hơn baseline.
    pair = "trivialaugment_geometric − baseline"
    if pair in set(comparison["pair"]):
        row = _overall(comparison[comparison["pair"] == pair])
        better = row["delta"] > 0 and bool(row["decisive"])
        k5 = NOT_REPLICATED if better else REPLICATED
        rows.append({"kỳ vọng": "K5", "kết luận": "TA chỉ phép hình học không hơn baseline", "DurianLDD": "5.10: −0,008, chưa kết luận",
                     "bộ thứ hai": f"{row['delta']:+.4f} ({row['kết luận']})", "kết quả": k5})
    else:
        rows.append({"kỳ vọng": "K5", "kết luận": "TA chỉ phép hình học không hơn baseline", "DurianLDD": "5.10: −0,008, chưa kết luận",
                     "bộ thứ hai": "nhánh không được train", "kết quả": NOT_MEASURED})
    return pd.DataFrame(rows)


def durian_family_degradation(settings: Mapping[str, Any]) -> dict[str, float]:
    """Độ sụt macro F1 trung bình theo họ của reference DurianLDD trên test (4.2)."""
    frame = pd.read_csv(_resolve(settings["durian"]["family_degradation"]))
    return {str(row.family): float(row.mean_degradation) for row in frame.itertuples()}
