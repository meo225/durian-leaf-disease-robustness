"""Đánh giá cuối trên tập test (task 6.1). Các hàm thuần dữ liệu, notebook 18 lo phần chạy mô hình.

Đặc tả và kỳ vọng đăng ký trước ở `docs/task-6.1-final-evaluation.md`, tham số khóa ở `configs/final_eval.yaml`.

Hai phạm vi điều kiện:
- `seen`: 14 họ × 3 mức của benchmark 4.1 (42 điều kiện), đã khóa từ 4.1.
- `unseen_v2`: bộ họ chưa thấy v2 (5.8). Họ vai trò test là thước đo chính, chưa từng được đo ở bất kỳ bước nào trước đó.
  Họ vai trò train, val được đo lại trên ảnh test để so với 5.11, báo riêng.

Quy ước dữ liệu giống `robustness_v2`: một cách đo là ma trận dự đoán (1 + C) × N, hàng đầu ảnh sạch. Các hệ triển khai được (không oracle)
có thêm xác suất (1 + C) × N × K để tính ECE, PR-AUC và risk-coverage. Mọi so sánh ghép cặp theo ảnh, dùng chung chỉ số bootstrap.

Notebook chạy theo phiên (`seen`, `unseen_v2`, `report`) vì một phiên Kaggle tối đa 12 giờ. Mỗi phiên ghi một file npz, phiên `report` đọc lại.
Mọi phiên dùng cùng commit và cùng cấu hình đã khóa, nên tính là một lần mở test, ghi một dòng trong SPLIT_PROTOCOL.md §3.4.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import average_precision_score, balanced_accuracy_score, precision_recall_fscore_support

from src.corruption.benchmark import ROOT, load_conditions, load_config
from src.evaluation import robustness_v2 as R
from src.evaluation.control_compare import split_name
from src.selector.calibrate import KEEP, CalibrationTable, assign_selector, macro_f1_rows
from src.selector.rules import RuleSelector

SETTINGS_PATH = "configs/final_eval.yaml"
PROTOCOL_PATH = "manifests/SPLIT_PROTOCOL.md"
SCOPES = ("seen", "unseen_v2")
STAGES = (*SCOPES, "report")
SEEN_ROLE = "seen"
# Khóa của một cách đo trong file npz: <nhóm>/<hệ>/<seed>. Nhóm là reference, retrained hoặc retrained_selector.
REFERENCE = "reference"
RETRAINED = "retrained"
RETRAINED_SELECTOR = "retrained_selector"


def _resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


# --- Cấu hình và cổng mở test -----------------------------------------------------------------------------------------------------------


def protocol_logged(task: str, protocol_path: str | Path = PROTOCOL_PATH) -> bool:
    """Bảng nhật ký mở test ở SPLIT_PROTOCOL.md §3.4 đã có dòng của task này chưa (dòng bắt đầu bằng `| <task>`)."""
    text = _resolve(protocol_path).read_text(encoding="utf-8")
    pattern = re.compile(rf"^\s*\|\s*{re.escape(task)}\b", re.MULTILINE)
    return bool(pattern.search(text))


def load_settings(path: str | Path = SETTINGS_PATH, require_open: bool = True, protocol_path: str | Path = PROTOCOL_PATH) -> dict[str, Any]:
    """Đọc `configs/final_eval.yaml` và kiểm mọi điều kiện để mở test.

    `require_open=False` chỉ dùng cho test đơn vị và để in cấu hình trước khi mở. Khi mở thật, cần FINAL_EVAL=1 (split DurianLDD),
    FINAL_FAMILY_EVAL=1 (họ vai trò test của bộ v2), hai config suy giảm đã khóa, và một dòng của task trong nhật ký mở test.
    """
    settings = yaml.safe_load(_resolve(path).read_text(encoding="utf-8"))
    if settings.get("task") != "6.1" or settings.get("split") != "test":
        raise ValueError("final_eval.yaml phải có task: '6.1' và split: test.")
    for key in ("seen", "unseen_v2"):
        if not load_config(settings[key]["config"]).get("locked"):
            raise PermissionError(f"Config {settings[key]['config']} chưa khóa. Không mở test.")
    roles = tuple(settings["unseen_v2"]["roles"])
    primary = tuple(settings["unseen_v2"]["primary_roles"])
    if not roles or not set(primary) <= set(roles) or not set(roles) <= {"train", "val", "test"}:
        raise ValueError("unseen_v2.roles phải nằm trong train, val, test và chứa primary_roles.")
    stats = settings["statistics"]
    if stats["k"] <= 0 or stats["bootstrap_resamples"] < 100 or stats["min_reference_drop"] <= 0 or int(stats["ece_bins"]) < 2:
        raise ValueError("statistics có giá trị không hợp lệ.")
    coverages = [float(value) for value in stats["coverages"]]
    if not coverages or any(not 0 < value <= 1 for value in coverages):
        raise ValueError("statistics.coverages phải nằm trong (0, 1].")
    if require_open:
        missing = [flag for flag in ("FINAL_EVAL", "FINAL_FAMILY_EVAL") if os.environ.get(flag) != "1"]
        if missing:
            raise PermissionError(f"6.1 mở test cần {missing} = 1.")
        if not protocol_logged(settings["task"], protocol_path):
            raise PermissionError(
                f"Chưa có dòng của task {settings['task']} trong bảng nhật ký mở test ({PROTOCOL_PATH}, mục 3 điểm 4). Thêm dòng, commit, rồi chạy lại."
            )
    return settings


def scope_conditions(settings: Mapping[str, Any], scope: str) -> dict[str, dict[str, Any]]:
    """Điều kiện của một phạm vi trên tập test. Không có điều kiện nào thì dừng."""
    if scope == "seen":
        conditions = load_conditions(settings["seen"]["config"], settings["split"])
    elif scope == "unseen_v2":
        conditions = load_conditions(settings["unseen_v2"]["config"], settings["split"], roles=tuple(settings["unseen_v2"]["roles"]))
    else:
        raise ValueError(f"Phạm vi không hợp lệ: {scope}. Hợp lệ: {SCOPES}.")
    if not conditions:
        raise ValueError(f"Phạm vi {scope} không có điều kiện nào.")
    return conditions


def family_info(conditions: Mapping[str, Mapping[str, Any]]) -> pd.DataFrame:
    """Mỗi họ một dòng: vai trò (seen cho benchmark 4.1) và nhóm (plan, extension hay nhóm MSD gần, xa)."""
    rows = {}
    for spec in conditions.values():
        rows.setdefault(spec["family"], {"family": spec["family"], "role": spec.get("role", SEEN_ROLE), "group": spec.get("group", "")})
    return pd.DataFrame(list(rows.values()))


# --- Dự đoán và xác suất từ bảng của bộ chọn ------------------------------------------------------------------------------------------


def selector_probabilities(table: CalibrationTable, selector: RuleSelector) -> np.ndarray:
    """Xác suất (1 + C) × N × K của bộ chọn: mỗi ảnh lấy xác suất của hành động bộ chọn chọn cho nó."""
    if table.probabilities is None:
        raise ValueError("Bảng không có xác suất.")
    chosen = assign_selector(table, selector)
    count, images = chosen.shape
    return table.probabilities[chosen, np.arange(count)[:, None], np.arange(images)[None, :]].astype(np.float32)


def reference_outputs(table: CalibrationTable, selector: RuleSelector, group: str = REFERENCE, seed: int = 42) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Dự đoán và xác suất của mọi hệ trên một model đóng băng: không xử lý, bộ chọn, ba oracle, và từng hành động cố định.

    Oracle dùng nhãn nên chỉ có dự đoán, không có xác suất. Khóa theo `key(group, hệ, seed)`.
    """
    predictions = {key(group, name, seed): matrix for name, matrix in R.system_predictions(table, selector).items()}
    probabilities = {key(group, "none", seed): table.probabilities[table.actions.index(KEEP)].astype(np.float32),
                     key(group, "selector", seed): selector_probabilities(table, selector)}
    for index, action in enumerate(table.actions):
        if action == KEEP:
            continue
        predictions[key(group, f"action:{action}", seed)] = table.predictions[index].astype(np.int64)
        probabilities[key(group, f"action:{action}", seed)] = table.probabilities[index].astype(np.float32)
    return predictions, probabilities


def model_outputs(model: Any, cache: Any, names: Sequence[str], pipeline_cfg: Mapping[str, Any], device: Any, batch_size: int = 64) -> tuple[np.ndarray, np.ndarray]:
    """Dự đoán (1 + C) × N và xác suất (1 + C) × N × K của một model trên ảnh sạch và từng điều kiện, không xử lý ảnh trước."""
    from src.evaluation.recovery_map import predict_probabilities

    probabilities = np.stack([predict_probabilities(model, cache.get(name), None, pipeline_cfg, device, batch_size=batch_size) for name in ("clean", *names)])
    if probabilities.shape[:2] != (len(names) + 1, len(cache)):
        raise RuntimeError(f"Xác suất có dạng {probabilities.shape}, cần {(len(names) + 1, len(cache))} × K.")
    return probabilities.argmax(axis=2).astype(np.int64), probabilities.astype(np.float32)


def key(group: str, system: str, seed: int) -> str:
    return f"{group}/{system}/{int(seed)}"


def parse_key(name: str) -> tuple[str, str, int]:
    group, system, seed = name.split("/")
    return group, system, int(seed)


# --- Lưu và đọc kết quả của một phiên ---------------------------------------------------------------------------------------------------


def save_stage(path: str | Path, scope: str, labels: np.ndarray, names: Sequence[str], predictions: Mapping[str, np.ndarray],
               probabilities: Mapping[str, np.ndarray], extra: Mapping[str, Any] | None = None) -> None:
    """Ghi dự đoán (int8) và xác suất (float16) của một phạm vi vào một file npz, kèm metadata JSON."""
    expected = (len(names) + 1, len(labels))
    for name, matrix in predictions.items():
        if matrix.shape != expected:
            raise ValueError(f"{name}: dự đoán có dạng {matrix.shape}, cần {expected}.")
    for name, matrix in probabilities.items():
        if matrix.shape[:2] != expected:
            raise ValueError(f"{name}: xác suất có dạng {matrix.shape}, cần {expected} × K.")
    arrays: dict[str, Any] = {"labels": np.asarray(labels, dtype=np.int64), "conditions": np.array(["clean", *names])}
    keys = sorted(predictions)
    arrays.update({f"pred_{i}": predictions[name].astype(np.int8) for i, name in enumerate(keys)})
    prob_keys = sorted(probabilities)
    arrays.update({f"prob_{i}": probabilities[name].astype(np.float16) for i, name in enumerate(prob_keys)})
    meta = {"scope": scope, "predictions": keys, "probabilities": prob_keys, **(dict(extra) if extra else {})}
    arrays["meta_json"] = np.array(json.dumps(meta, ensure_ascii=False))
    np.savez_compressed(path, **arrays)


def load_stage(path: str | Path) -> dict[str, Any]:
    """Đọc file của `save_stage`: scope, labels, names (không gồm clean), predictions, probabilities, meta."""
    with np.load(path, allow_pickle=False) as data:
        meta = json.loads(str(data["meta_json"]))
        conditions = [str(name) for name in data["conditions"]]
        return {
            "scope": meta["scope"], "labels": data["labels"].astype(np.int64), "names": conditions[1:], "meta": meta,
            "predictions": {name: data[f"pred_{i}"].astype(np.int64) for i, name in enumerate(meta["predictions"])},
            "probabilities": {name: data[f"prob_{i}"].astype(np.float32) for i, name in enumerate(meta["probabilities"])},
        }


def find_stage(scope: str, roots: Sequence[str | Path]) -> Path | None:
    """File `final_eval_<scope>.npz` đầu tiên tìm thấy trong các thư mục (thư mục làm việc trước, rồi output phiên trước đã thêm làm input)."""
    for root in roots:
        root = Path(root)
        if not root.is_dir():
            continue
        found = sorted(root.rglob(f"final_eval_{scope}.npz"))
        if found:
            return found[0]
    return None


# --- Chỉ số từ xác suất --------------------------------------------------------------------------------------------------------------------


def expected_calibration_error(probabilities: np.ndarray, labels: np.ndarray, bins: int = 15) -> float:
    """ECE theo độ tin cậy cao nhất, chia `bins` khoảng bằng nhau trên [0, 1], trọng số theo số ảnh mỗi khoảng."""
    probabilities = np.asarray(probabilities, dtype=float)
    labels = np.asarray(labels, dtype=np.int64)
    if probabilities.ndim != 2 or len(probabilities) != len(labels) or len(labels) == 0:
        raise ValueError("Cần xác suất N × K và N nhãn, N > 0.")
    confidence = probabilities.max(axis=1)
    correct = probabilities.argmax(axis=1) == labels
    edges = np.linspace(0.0, 1.0, bins + 1)
    position = np.clip(np.digitize(confidence, edges[1:-1], right=True), 0, bins - 1)
    total = 0.0
    for b in range(bins):
        mask = position == b
        if mask.any():
            total += mask.mean() * abs(correct[mask].mean() - confidence[mask].mean())
    return float(total)


def risk_coverage(probabilities: np.ndarray, labels: np.ndarray) -> pd.DataFrame:
    """Đường risk-coverage: giữ lại ảnh theo độ tin cậy giảm dần, risk là tỉ lệ sai trong phần giữ lại. Ảnh cùng độ tin cậy vào cùng lúc."""
    probabilities = np.asarray(probabilities, dtype=float)
    confidence = probabilities.max(axis=1)
    wrong = (probabilities.argmax(axis=1) != np.asarray(labels)).astype(float)
    order = np.argsort(-confidence, kind="stable")
    confidence, wrong = confidence[order], wrong[order]
    cumulative = np.cumsum(wrong)
    # Chỉ giữ điểm cuối của mỗi nhóm cùng độ tin cậy.
    last = np.r_[confidence[1:] != confidence[:-1], True]
    kept = np.flatnonzero(last) + 1
    return pd.DataFrame({"coverage": kept / len(wrong), "risk": cumulative[kept - 1] / kept, "threshold": confidence[kept - 1]})


def aurc(probabilities: np.ndarray, labels: np.ndarray) -> float:
    """Diện tích dưới đường risk-coverage (thấp hơn là tốt hơn), tính theo từng ảnh."""
    probabilities = np.asarray(probabilities, dtype=float)
    confidence = probabilities.max(axis=1)
    wrong = (probabilities.argmax(axis=1) != np.asarray(labels)).astype(float)
    wrong = wrong[np.argsort(-confidence, kind="stable")]
    return float(np.mean(np.cumsum(wrong) / np.arange(1, len(wrong) + 1)))


def selective_rows(probabilities: np.ndarray, labels: np.ndarray, coverages: Sequence[float]) -> list[dict[str, float]]:
    """Ở mỗi mức coverage: ngưỡng độ tin cậy, tỉ lệ từ chối và độ chính xác của phần giữ lại."""
    probabilities = np.asarray(probabilities, dtype=float)
    confidence = probabilities.max(axis=1)
    correct = probabilities.argmax(axis=1) == np.asarray(labels)
    order = np.argsort(-confidence, kind="stable")
    rows = []
    for coverage in coverages:
        keep = max(1, int(round(float(coverage) * len(order))))
        chosen = order[:keep]
        rows.append({"coverage": float(coverage), "threshold": float(confidence[chosen].min()), "rejected": 1.0 - keep / len(order),
                     "kept_accuracy": float(correct[chosen].mean())})
    return rows


def pr_auc_macro(probabilities: np.ndarray, labels: np.ndarray, classes: int) -> float:
    """PR-AUC (average precision) một lớp so với phần còn lại, trung bình các lớp có mặt trong nhãn."""
    labels = np.asarray(labels, dtype=np.int64)
    scores = [average_precision_score(labels == c, probabilities[:, c]) for c in range(classes) if (labels == c).any()]
    if not scores:
        raise ValueError("Không có lớp nào có mặt.")
    return float(np.mean(scores))


def classification_summary(labels: np.ndarray, probabilities: np.ndarray, classes: int, bins: int = 15) -> dict[str, float]:
    """Accuracy, precision, recall, F1 macro, balanced accuracy, PR-AUC macro, ECE và AURC trên một tập ảnh."""
    labels = np.asarray(labels, dtype=np.int64)
    predictions = np.asarray(probabilities).argmax(axis=1)
    precision, recall, f1, _ = precision_recall_fscore_support(labels, predictions, labels=list(range(classes)), average="macro", zero_division=0)
    return {
        "accuracy": float((predictions == labels).mean()), "precision_macro": float(precision), "recall_macro": float(recall),
        "f1_macro": float(f1), "balanced_accuracy": float(balanced_accuracy_score(labels, predictions)),
        "pr_auc_macro": pr_auc_macro(probabilities, labels, classes), "ece": expected_calibration_error(probabilities, labels, bins),
        "aurc": aurc(probabilities, labels),
    }


def pooled(matrix: np.ndarray, labels: np.ndarray, rows: Sequence[int] | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Gộp các hàng (điều kiện) của ma trận (1 + C) × N (× K) thành một tập ảnh dài, kèm nhãn lặp lại."""
    rows = list(range(1, matrix.shape[0])) if rows is None else list(rows)
    return np.concatenate([matrix[row] for row in rows]), np.tile(np.asarray(labels), len(rows))


def metric_table(labels: np.ndarray, names: Sequence[str], probabilities: Mapping[str, np.ndarray], classes: int, bins: int,
                 roles: Mapping[str, str] | None = None) -> pd.DataFrame:
    """Mỗi hệ triển khai được một dòng cho ảnh sạch, một dòng cho mọi điều kiện gộp lại và (nếu có) một dòng cho mỗi vai trò họ."""
    families = [split_name(name)[0] for name in names]
    subsets: dict[str, list[int]] = {"clean": [0], "corrupted": list(range(1, len(names) + 1))}
    if roles:
        for role in dict.fromkeys(roles[f] for f in families):
            subsets[f"role:{role}"] = [i + 1 for i, family in enumerate(families) if roles[family] == role]
    rows = []
    for name, matrix in probabilities.items():
        group, system, seed = parse_key(name)
        for subset, indices in subsets.items():
            probs, y = pooled(matrix, labels, indices)
            rows.append({"group": group, "system": system, "seed": seed, "subset": subset, "images": len(y), **classification_summary(y, probs, classes, bins)})
    return pd.DataFrame(rows)


def risk_coverage_table(labels: np.ndarray, probabilities: Mapping[str, np.ndarray], coverages: Sequence[float]) -> pd.DataFrame:
    """Nhánh từ chối: ở mỗi coverage, tỉ lệ từ chối và độ chính xác phần giữ lại, trên ảnh sạch và trên mọi điều kiện gộp."""
    rows = []
    for name, matrix in probabilities.items():
        group, system, seed = parse_key(name)
        for subset, indices in (("clean", [0]), ("corrupted", None)):
            probs, y = pooled(matrix, labels, indices)
            rows += [{"group": group, "system": system, "seed": seed, "subset": subset, **row} for row in selective_rows(probs, y, coverages)]
    return pd.DataFrame(rows)


# --- Lỗi suy giảm kiểu ImageNet-C ---------------------------------------------------------------------------------------------------------


def corruption_errors(scores: pd.DataFrame, base: str, min_drop: float = 1e-6) -> pd.DataFrame:
    """CE, rCE và độ sụt trung bình theo họ, so với hệ nền `base` (Hendrycks và Dietterich 2019, dùng lỗi = 1 − macro F1 thay cho top-1).

    `scores` có cột system, condition, family, macro_f1 và một dòng `clean` cho mỗi hệ. CE_f = Σ_s lỗi hệ / Σ_s lỗi nền.
    rCE_f = Σ_s (F1 sạch − F1)_hệ / Σ_s (F1 sạch − F1)_nền, NaN khi nền gần như không sụt ở họ đó. Dòng `mean` là mCE, rCE trung bình và độ sụt trung bình.
    """
    if base not in set(scores["system"]):
        raise ValueError(f"Không có hệ nền {base}.")
    clean = scores[scores["condition"] == "clean"].set_index("system")["macro_f1"]
    corrupted = scores[scores["condition"] != "clean"]
    error = corrupted.assign(error=1.0 - corrupted["macro_f1"], drop=corrupted["system"].map(clean) - corrupted["macro_f1"])
    sums = error.groupby(["system", "family"], sort=False)[["error", "drop"]].sum()
    means = error.groupby(["system", "family"], sort=False)["drop"].mean()
    base_sums = sums.loc[base]
    rows = []
    for (system, family), values in sums.iterrows():
        base_error, base_drop = base_sums.loc[family, "error"], base_sums.loc[family, "drop"]
        rows.append({
            "system": system, "family": family, "ce": values["error"] / base_error if base_error > 0 else np.nan,
            "rce": values["drop"] / base_drop if base_drop > min_drop else np.nan, "mean_drop": float(means.loc[(system, family)]),
        })
    frame = pd.DataFrame(rows)
    summary = frame.groupby("system", sort=False)[["ce", "rce", "mean_drop"]].mean().reset_index().assign(family="mean")
    return pd.concat([frame, summary[frame.columns]], ignore_index=True)


def score_frame(labels: np.ndarray, names: Sequence[str], predictions: Mapping[str, np.ndarray], classes: int) -> pd.DataFrame:
    """Macro F1 từng điều kiện của mọi cách đo, cột group, system, seed, condition, family, severity, macro_f1."""
    rows = [R.condition_scores(labels, matrix, names, classes).assign(group=parse_key(name)[0], system=parse_key(name)[1], seed=parse_key(name)[2])
            for name, matrix in predictions.items()]
    return pd.concat(rows, ignore_index=True)


def seed_mean_scores(frame: pd.DataFrame) -> pd.DataFrame:
    """Trung bình seed của bảng điều kiện, system đặt tên theo nhóm: `reference:none`, `retrained:degradation`, ..."""
    named = frame.assign(system=frame["group"] + ":" + frame["system"])
    return named.groupby(["system", "condition", "family", "severity"], sort=False)["macro_f1"].mean().reset_index()


# --- Ghép bảng của một phạm vi ---------------------------------------------------------------------------------------------------------------


def _collect(predictions: Mapping[str, np.ndarray], group: str) -> dict[str, dict[int, np.ndarray]]:
    out: dict[str, dict[int, np.ndarray]] = {}
    for name, matrix in predictions.items():
        g, system, seed = parse_key(name)
        if g == group:
            out.setdefault(system, {})[seed] = matrix
    return out


def build_scope_tables(stage: Mapping[str, Any], class_names: Sequence[str], settings: Mapping[str, Any],
                       roles: Mapping[str, str] | None = None) -> dict[str, pd.DataFrame]:
    """Mọi bảng của một phạm vi từ file `save_stage` đã đọc.

    Phần dùng chung với 5.11 (`robustness_v2.build_tables`): bốn hệ trên reference, các nhánh huấn luyện lại theo quy tắc 2,5 SD, phần ΔF1 lấy lại,
    phân phối lớp dự đoán. Phần riêng của 6.1: hành động cố định, huấn luyện lại cộng bộ chọn, CE và rCE, chỉ số từ xác suất, risk-coverage.
    """
    labels, names = stage["labels"], stage["names"]
    predictions, probabilities = stage["predictions"], stage["probabilities"]
    classes = len(class_names)
    stats = settings["statistics"]
    reference = {system: runs[42] for system, runs in _collect(predictions, REFERENCE).items() if system in R.SYSTEMS}
    retrained = _collect(predictions, RETRAINED)
    tables = R.build_tables(labels, names, class_names, reference, retrained, settings)

    indices = R.bootstrap_indices(len(labels), int(stats["bootstrap_resamples"]), int(stats["bootstrap_seed"]))
    none = R.family_scores(labels, reference["none"], names, classes, indices)
    actions = {system: runs[42] for system, runs in _collect(predictions, REFERENCE).items() if system.startswith("action:")}
    tables["fixed_actions_vs_none"] = pd.concat(
        [R.paired_table(R.family_scores(labels, matrix, names, classes, indices), none).assign(system=system) for system, matrix in actions.items()],
        ignore_index=True,
    )
    combined = _collect(predictions, RETRAINED_SELECTOR)
    rows = []
    for arm, runs in combined.items():
        if arm.endswith(":none"):
            continue
        base = arm.split(":")[0]
        with_selector = R.mean_scores([R.family_scores(labels, matrix, names, classes, indices) for matrix in runs.values()])
        without = R.mean_scores([R.family_scores(labels, combined[f"{base}:none"][seed], names, classes, indices) for seed in runs])
        rows.append(R.paired_table(with_selector, without).assign(system=f"{base} + bộ chọn", seeds=len(runs)))
    if rows:
        tables["retrained_selector_vs_retrained"] = pd.concat(rows, ignore_index=True)

    scores = score_frame(labels, names, predictions, classes)
    means = seed_mean_scores(scores)
    tables["corruption_errors"] = corruption_errors(means, base=f"{REFERENCE}:none")
    tables["metrics"] = metric_table(labels, names, probabilities, classes, int(stats["ece_bins"]), roles)
    tables["risk_coverage"] = risk_coverage_table(labels, probabilities, [float(value) for value in stats["coverages"]])
    if roles:
        for name in ("systems_vs_none", "fixed_actions_vs_none", "retrained_comparison", "retrained_vs_baseline_ci", "recovered_fraction"):
            if name in tables and "family" in tables[name]:
                tables[name]["role"] = tables[name]["family"].map(dict(roles)).fillna("")
        tables["role_summary"] = role_summary(scores, roles)
    return tables


def role_summary(scores: pd.DataFrame, roles: Mapping[str, str]) -> pd.DataFrame:
    """Macro F1 trung bình theo vai trò họ (mỗi họ một phiếu), cho mọi hệ, trung bình seed."""
    corrupted = scores[scores["condition"] != "clean"].assign(role=lambda frame: frame["family"].map(dict(roles)))
    per_family = corrupted.groupby(["group", "system", "seed", "role", "family"])["macro_f1"].mean().reset_index()
    per_seed = per_family.groupby(["group", "system", "seed", "role"])["macro_f1"].mean().reset_index()
    return per_seed.groupby(["group", "system", "role"])["macro_f1"].agg(["mean", "std", "count"]).reset_index()


# --- Độ trễ ---------------------------------------------------------------------------------------------------------------------------


def time_call(function: Callable[[], Any], repeats: int, warmup: int = 3, sync: Callable[[], None] | None = None) -> dict[str, float]:
    """Thời gian một lần gọi (ms): trung vị và phân vị 90 trên `repeats` lần, sau `warmup` lần chạy bỏ đi. `sync` để đợi GPU xong."""
    if repeats < 1:
        raise ValueError("repeats phải ≥ 1.")
    for _ in range(warmup):
        function()
    if sync:
        sync()
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        function()
        if sync:
            sync()
        samples.append((time.perf_counter() - start) * 1000.0)
    return {"median_ms": float(np.median(samples)), "p90_ms": float(np.quantile(samples, 0.9)), "repeats": int(repeats)}


def selector_size(selector: RuleSelector) -> dict[str, int]:
    """Kích thước bộ chọn: số luật, số mệnh đề (mỗi mệnh đề một ngưỡng học trên validation) và số đặc trưng dùng tới."""
    clauses = sum(len(rule.clauses) for rule in selector.rules)
    return {"rules": len(selector.rules), "thresholds": clauses, "features": len(selector.features_used())}
