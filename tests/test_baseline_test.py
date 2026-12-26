"""Test cho phép đo baseline trên test (task 3.5). Không đọc ảnh, không mở tập test."""

import numpy as np
import pytest
import torch
from sklearn.metrics import f1_score

from src.evaluation import baseline_test as bt


def test_settings_cover_all_phase3_models():
    assert set(bt.load_settings()["models"]) == {"hog_svm", "mobilenetv3_small", "resnet50", "convnext_tiny", "swin_tiny"}


def test_macro_f1_matches_sklearn_including_empty_class():
    rng = np.random.default_rng(0)
    labels, predictions = rng.integers(0, 4, 200), rng.integers(0, 4, 200)
    expected = f1_score(labels, predictions, labels=list(range(5)), average="macro", zero_division=0)
    assert bt.macro_f1(labels, predictions, 5) == pytest.approx(expected)


def test_open_needs_flag_and_log_row(tmp_path, monkeypatch):
    settings = bt.load_settings()
    log = tmp_path / "log.md"
    log.write_text("| 6.1 đánh giá cuối |\n", encoding="utf-8")
    monkeypatch.delenv("FINAL_EVAL", raising=False)
    with pytest.raises(PermissionError, match="FINAL_EVAL"):
        bt.check_open(settings, log)
    monkeypatch.setenv("FINAL_EVAL", "1")
    with pytest.raises(PermissionError, match="nhật ký"):
        bt.check_open(settings, log)
    log.write_text("| 3.5 baseline |\n", encoding="utf-8")
    bt.check_open(settings, log)


def test_val_mismatch_stops_before_test(tmp_path, monkeypatch):
    settings = {**bt.load_settings(), "checkpoint_dir": str(tmp_path), "output_dir": str(tmp_path / "out")}
    torch.save({"best_epoch": 23, "val_macro_f1": 0.9720385605591563}, tmp_path / "resnet50_seed42.pt")
    opened = []

    def predictor(split):
        opened.append(split)
        return np.array([0, 1, 2, 3, 4]), np.eye(5)[[1, 2, 3, 4, 0]]

    monkeypatch.setattr(bt, "_timm_predictor", lambda *args: predictor)
    with pytest.raises(ValueError, match="không tái hiện"):
        bt.measure("resnet50", settings["models"]["resnet50"], settings, {"classes": list("abcde")})
    assert opened == ["val"]


def test_checkpoint_of_another_run_is_rejected(tmp_path, monkeypatch):
    """Lần train khác có điểm gần bằng vẫn bị chặn (đã xảy ra với ResNet-50 cấu hình cũ)."""
    settings = {**bt.load_settings(), "checkpoint_dir": str(tmp_path), "output_dir": str(tmp_path / "out")}
    torch.save({"best_epoch": 19, "val_macro_f1": 0.96794}, tmp_path / "resnet50_seed42.pt")
    monkeypatch.setattr(bt, "_timm_predictor", lambda *args: pytest.fail("không được chạy model"))
    with pytest.raises(ValueError, match="lần train khác"):
        bt.measure("resnet50", settings["models"]["resnet50"], settings, {"classes": list("abcde")})


def test_report_rejects_mismatched_label_order(tmp_path):
    settings = {**bt.load_settings(), "output_dir": str(tmp_path), "bootstrap_resamples": 10}
    scores = np.full((5, 5), 0.1) + np.eye(5) * 0.5
    for name, labels in (("resnet50", [0, 1, 2, 3, 4]), ("swin_tiny", [1, 0, 2, 3, 4])):
        np.savez(tmp_path / f"predictions_{name}.npz", labels=np.array(labels), scores=scores, predictions=scores.argmax(axis=1))
    with pytest.raises(ValueError, match="thứ tự nhãn"):
        bt.build_report(settings, {"classes": list("abcde")})
