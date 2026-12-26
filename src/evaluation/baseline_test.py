"""Đo các baseline ở Phase 3 trên ảnh test sạch (task 3.5).

Bảng so sánh mô hình ở Phase 3 chỉ có số validation. Module này đo cùng các checkpoint seed 42 trên 888 ảnh test sạch, một lần, để báo cáo.
Kết quả không dùng để chọn lại reference model.

Mỗi model đi qua hai bước:
1. Checkpoint phải đúng là lần train đã ghi trong repo (cùng epoch được chọn và macro F1 validation), rồi chạy trên validation phải tái hiện điểm đó.
   Sai một trong hai thì dừng, chưa đọc ảnh test.
2. Chạy trên test, ghi xác suất từng ảnh vào `predictions_<model>.npz`.
Model `stored` dùng lại xác suất đã lưu ở lần mở test trước. Thiếu checkpoint thì bỏ qua model đó và nêu tên.

    FINAL_EVAL=1 python -m src.evaluation.baseline_test            # đo model có checkpoint, rồi dựng bảng
    python -m src.evaluation.baseline_test --report-only           # chỉ dựng lại bảng từ dự đoán đã lưu
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd
import yaml

from src.evaluation.final_eval import classification_summary, protocol_logged

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = "configs/baseline_test.yaml"
KINDS = ("timm", "hog_svm", "stored")


def _resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def load_settings(path: str | Path = SETTINGS_PATH) -> dict[str, Any]:
    settings = yaml.safe_load(_resolve(path).read_text(encoding="utf-8"))
    if settings.get("task") != "3.5" or settings.get("split") != "test":
        raise ValueError("baseline_test.yaml phải có task: '3.5' và split: test.")
    for name, spec in settings["models"].items():
        if spec.get("kind") not in KINDS:
            raise ValueError(f"Model {name}: kind không hợp lệ: {spec.get('kind')}.")
    return settings


def check_open(settings: Mapping[str, Any], protocol_path: str | Path | None = None) -> None:
    """Chỉ mở test khi có FINAL_EVAL=1 và dòng nhật ký của task."""
    if os.environ.get("FINAL_EVAL") != "1":
        raise PermissionError("Task 3.5 mở test cần FINAL_EVAL=1.")
    logged = protocol_logged(settings["task"]) if protocol_path is None else protocol_logged(settings["task"], protocol_path)
    if not logged:
        raise PermissionError("Chưa có dòng `| 3.5 ...` trong bảng nhật ký mở test (manifests/SPLIT_PROTOCOL.md).")


def macro_f1(labels: np.ndarray, predictions: np.ndarray, classes: int) -> float:
    """Macro F1 từ ma trận nhầm lẫn, đủ nhanh cho bootstrap. Lớp không có mẫu và không được đoán tính F1 = 0."""
    matrix = np.bincount(labels * classes + predictions, minlength=classes * classes).reshape(classes, classes)
    total = matrix.sum(axis=0) + matrix.sum(axis=1)
    return float(np.divide(2.0 * np.diag(matrix), total, out=np.zeros(classes), where=total > 0).mean())


def bootstrap_interval(labels: np.ndarray, predictions: np.ndarray, classes: int, resamples: int, seed: int) -> tuple[float, float]:
    """Khoảng bootstrap 95% theo ảnh của macro F1. Cùng seed cho mọi model nên các mẫu lặp giống nhau."""
    indices = np.random.default_rng(seed).integers(0, len(labels), size=(resamples, len(labels)))
    values = [macro_f1(labels[row], predictions[row], classes) for row in indices]
    low, high = np.quantile(values, [0.025, 0.975])
    return float(low), float(high)


def _dataset(split: str, pipeline_cfg: Mapping[str, Any], transform: Any) -> Any:
    from src.data.dataset import DurianDataset
    from src.data.splits import get_split

    return DurianDataset(get_split(split), _resolve(pipeline_cfg["image_root"]), transform, pipeline_cfg["classes"])


def check_identity(name: str, checkpoint: Path, record: Mapping[str, Any]) -> None:
    """Checkpoint .pt phải là đúng lần train của bản ghi: cùng `best_epoch` và `val_macro_f1`.

    Chỉ so điểm validation chạy lại là chưa đủ: một lần train với cấu hình khác có thể cho điểm gần bằng.
    """
    import torch

    saved = torch.load(checkpoint, map_location="cpu")
    same_epoch = saved.get("best_epoch") == record["best_epoch"]
    if not same_epoch or abs(float(saved["val_macro_f1"]) - float(record["val_macro_f1"])) > 1e-6:
        raise ValueError(
            f"{name}: checkpoint là lần train khác (epoch {saved.get('best_epoch')}, val {saved['val_macro_f1']:.4f}), "
            f"bản ghi trong repo là epoch {record['best_epoch']}, val {record['val_macro_f1']:.4f}. Chưa mở test."
        )


def _timm_predictor(spec: Mapping[str, Any], checkpoint: Path, pipeline_cfg: Mapping[str, Any]) -> Any:
    import torch
    from torch.utils.data import DataLoader

    from src.data.transforms import build_eval_transform
    from src.evaluation.condition_predictions import predict_probabilities
    from src.evaluation.reference import load_trained_model

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_cfg = yaml.safe_load(_resolve(spec["train_config"]).read_text(encoding="utf-8"))
    model = load_trained_model(train_cfg, checkpoint, len(pipeline_cfg["classes"]), device)

    def predict(split: str) -> tuple[np.ndarray, np.ndarray]:
        dataset = _dataset(split, pipeline_cfg, build_eval_transform(pipeline_cfg))
        return predict_probabilities(model, DataLoader(dataset, batch_size=int(pipeline_cfg["batch_size"]), shuffle=False), device)

    return predict


def _hog_predictor(checkpoint: Path, pipeline_cfg: Mapping[str, Any]) -> Any:
    import joblib

    from src.data.transforms import ConditionalResize
    from src.training.hog_svm import hog_features

    bundle = joblib.load(checkpoint)
    resize = ConditionalResize(size=int(pipeline_cfg["image_size"]))

    def predict(split: str) -> tuple[np.ndarray, np.ndarray]:
        dataset = _dataset(split, pipeline_cfg, lambda image: hog_features(resize(image), bundle["hog"]))
        items = [dataset[index] for index in range(len(dataset))]
        features = np.stack([item[0] for item in items])
        classifier = bundle["classifier"]
        # SVM không cho xác suất: điểm quyết định dùng cho PR-AUC, nhãn dự đoán lấy từ predict (có thể khác argmax khi phá hòa).
        return (np.asarray([item[1] for item in items], dtype=np.int64), classifier.decision_function(features).astype(np.float32),
                classifier.predict(features).astype(np.int64))

    return predict


def measure(name: str, spec: Mapping[str, Any], settings: Mapping[str, Any], pipeline_cfg: Mapping[str, Any]) -> Path | None:
    """Kiểm trên validation rồi đo test. Trả về file dự đoán, hoặc None nếu thiếu checkpoint."""
    checkpoint = _resolve(settings["checkpoint_dir"]) / spec["checkpoint"]
    if not checkpoint.is_file():
        print(f"{name}: thiếu {checkpoint.name}, bỏ qua.", flush=True)
        return None
    classes = len(pipeline_cfg["classes"])
    record = json.loads(_resolve(spec["val_record"]).read_text(encoding="utf-8"))
    if spec["kind"] == "timm":
        check_identity(name, checkpoint, record)
    predictor = _hog_predictor(checkpoint, pipeline_cfg) if spec["kind"] == "hog_svm" else _timm_predictor(spec, checkpoint, pipeline_cfg)

    def run(split: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        output = predictor(split)
        labels, scores = output[0], output[1]
        return labels, scores, output[2] if len(output) == 3 else scores.argmax(axis=1).astype(np.int64)

    labels, _, predictions = run("val")
    expected = record["val_macro_f1"]
    actual = macro_f1(labels, predictions, classes)
    print(f"{name}: validation macro F1 {actual:.4f}, đã ghi {expected:.4f}", flush=True)
    if abs(actual - expected) > float(settings["val_tolerance"]):
        raise ValueError(f"{name}: checkpoint không tái hiện điểm validation. Chưa mở test.")

    check_open(settings)
    labels, scores, predictions = run("test")
    target = _resolve(settings["output_dir"]) / f"predictions_{name}.npz"
    target.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(target, labels=labels, scores=scores, predictions=predictions, val_macro_f1=actual)
    print(f"{name}: test macro F1 {macro_f1(labels, predictions, classes):.4f}", flush=True)
    return target


def build_report(settings: Mapping[str, Any], pipeline_cfg: Mapping[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bảng chỉ số và ma trận nhầm lẫn từ các file dự đoán đang có."""
    names = list(pipeline_cfg["classes"])
    folder = _resolve(settings["output_dir"])
    rows, confusions, reference_labels = [], [], None
    for name, spec in settings["models"].items():
        path = folder / f"predictions_{name}.npz"
        if not path.is_file():
            continue
        with np.load(path) as data:
            labels, scores, predictions = data["labels"], data["scores"], data["predictions"].astype(np.int64)
        if reference_labels is None:
            reference_labels = labels
        elif not np.array_equal(reference_labels, labels):
            raise ValueError(f"{name}: thứ tự nhãn test khác các model còn lại.")
        summary = classification_summary(labels, scores, len(names), int(settings["ece_bins"]))
        if spec["kind"] == "hog_svm":
            # Điểm quyết định của SVM không phải xác suất: không có ECE và AURC, và chỉ số phân loại tính từ nhãn predict.
            from sklearn.metrics import accuracy_score, precision_recall_fscore_support

            precision, recall, f1, _ = precision_recall_fscore_support(labels, predictions, average="macro", zero_division=0)
            summary.update(accuracy=float(accuracy_score(labels, predictions)), precision_macro=float(precision), recall_macro=float(recall),
                           f1_macro=float(f1), balanced_accuracy=float(recall), ece=np.nan, aurc=np.nan)
        low, high = bootstrap_interval(labels, predictions, len(names), int(settings["bootstrap_resamples"]), int(settings["bootstrap_seed"]))
        record = json.loads(_resolve(spec["val_record"]).read_text(encoding="utf-8"))
        rows.append({"model": name, "label": spec["label"], "seed": 42, "images": len(labels), "val_f1_macro": record["val_macro_f1"],
                     **summary, "f1_low": low, "f1_high": high, "parameters": record["trainable_parameters"],
                     "source": spec.get("source", "task 3.5")})
        matrix = np.bincount(labels * len(names) + predictions, minlength=len(names) ** 2).reshape(len(names), -1)
        confusions.extend({"model": name, "true": true, **dict(zip(names, map(int, matrix[index])))} for index, true in enumerate(names))
    return pd.DataFrame(rows), pd.DataFrame(confusions)


def main(report_only: bool = False) -> pd.DataFrame:
    settings = load_settings()
    pipeline_cfg = yaml.safe_load(_resolve(settings["pipeline_config"]).read_text(encoding="utf-8"))
    folder = _resolve(settings["output_dir"])
    if not report_only:
        check_open(settings)
        for name, spec in settings["models"].items():
            # Đã đo thì không mở test lại cho model đó.
            if spec["kind"] != "stored" and not (folder / f"predictions_{name}.npz").is_file():
                measure(name, spec, settings, pipeline_cfg)
    table, confusion = build_report(settings, pipeline_cfg)
    folder.mkdir(parents=True, exist_ok=True)
    table.to_csv(folder / "baseline_test_metrics.csv", index=False, lineterminator="\n")
    confusion.to_csv(folder / "baseline_test_confusion.csv", index=False, lineterminator="\n")
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report-only", action="store_true", help="chỉ dựng lại bảng, không mở test")
    print(main(parser.parse_args().report_only).round(4).to_string())
