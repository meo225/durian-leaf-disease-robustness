"""Test phần không cần checkpoint của demo (task 7.2)."""

import random
from collections import Counter

import numpy as np
import pytest
import yaml

pytest.importorskip("gradio")

from app import demo
from src.inference import CONFIG_PATH, Prediction, Result, _resolve

CONFIG = yaml.safe_load(_resolve(CONFIG_PATH).read_text(encoding="utf-8"))
LABELS = CONFIG["labels"]
A, B = list(LABELS)[:2]


def result(before: str, after: str, action: str = "unsharp_strong", confidence: float = 0.9) -> Result:
    def item(branch: str, label: str) -> Prediction:
        rest = (1 - confidence) / (len(LABELS) - 1)
        return Prediction(branch, label, confidence, {name: confidence if name == label else rest for name in LABELS}, 1.0, confidence < CONFIG["low_confidence"])

    image = np.zeros((8, 8, 3), dtype=np.uint8)
    return Result(action, {}, {"none": item("none", before), "selector": item("selector", after)}, image, image)


def test_samples_come_from_test_split_only(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "ROOT", tmp_path)
    for name in ("a", "b", "c"):
        (tmp_path / f"{name}.jpg").write_bytes(b"")
    (tmp_path / "m.csv").write_text(f"image_path,class_name,group_id,split\na.jpg,{A},0,test\nb.jpg,{A},1,train\nc.jpg,{B},2,val\nmat.jpg,{B},3,test\n", encoding="utf-8")
    config = {"manifest": "m.csv", "image_root": ".", "split": "test"}
    assert [(item.path[-5:], item.label) for item in demo.load_samples(config)] == [("a.jpg", A)]
    assert demo.load_samples({**config, "manifest": "khong_co.csv"}) == []


def test_draw_is_balanced_and_filters_by_class():
    samples = [demo.Sample(f"{name}{k}", name) for name in LABELS for k in range(10)]
    assert set(Counter(item.label for item in demo.draw(samples, demo.ALL, 15, random.Random(0))).values()) == {3}
    assert {item.label for item in demo.draw(samples, A, 6, random.Random(0))} == {A}


@pytest.mark.parametrize(("before", "after", "phrase", "bad"), [(A, A, "đều đoán đúng", False), (B, A, "sai thành đúng", False), (A, B, "đúng thành sai", True),
                                                                (B, B, "vẫn đoán sai", True)])
def test_verdict_reports_both_directions(before, after, phrase, bad):
    text, flag = demo.verdict(result(before, after), A, LABELS)
    assert phrase in text and flag is bad


def test_unknown_label_never_claims_correctness():
    page = demo.render(result(A, A, "keep", 0.5), None, "blur", 3, LABELS, {})
    assert "✓" not in page and "✗" not in page and "nên chụp lại" in page


def test_every_family_exists_in_benchmark_and_test_accuracy_matches_report():
    accuracy = demo.load_test_accuracy([_resolve(path) for path in CONFIG["samples"]["test_predictions"]])
    names = {demo.condition_name(family, level) for family in demo.NAMES for _, level in demo.LEVELS}
    assert names == set(accuracy)
    assert accuracy["blur_s3"] == (634, 672, 843, 888)
    assert [round(value / 8.88, 1) for value in accuracy["inc_snow_s3"][:3]] == [58.2, 59.6, 62.2]


def test_new_families_match_locked_config():
    config = yaml.safe_load(_resolve(CONFIG["unseen_corruption_config"]).read_text(encoding="utf-8"))
    assert set(demo.NEW_ORDER) == set(config["families"]) and not set(demo.NEW_ORDER) & set(demo.ORDER)


def test_retrained_card_says_whether_the_family_was_learned():
    item = result(A, A)
    item.predictions["retrained"] = item.predictions["none"]
    assert "Đã học trước" in demo.render(item, A, "blur", 3, LABELS, {})
    assert "Chưa học kiểu ảnh này" in demo.render(item, A, "inc_snow", 3, LABELS, {})


def test_headings_follow_the_steps():
    def states(leaf, condition):
        return [text.split('"')[1].split()[1] for text in demo.headings(leaf, condition)]
    assert states(None, None) == ["dang", "cho", "cho"]
    assert states("Đốm tảo", None) == ["xong", "dang", "cho"]
    assert states("Đốm tảo", "Mờ") == ["xong", "xong", "xong"]
