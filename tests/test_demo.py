"""Test phần không cần checkpoint của demo (task 7.2)."""

import json
import random
from collections import Counter

import numpy as np
import pytest
import yaml

pytest.importorskip("gradio")

from app import demo, evidence, views
from app.methods import METHODS, Run
from src.selector.rules import RuleSelector
from src.inference import CONFIG_PATH, _resolve

CONFIG = yaml.safe_load(_resolve(CONFIG_PATH).read_text(encoding="utf-8"))
LABELS = CONFIG["labels"]
A, B = list(LABELS)[:2]


def run(method: str, label: str, action: str | None = None, confidence: float = 0.9) -> Run:
    rest = (1 - confidence) / (len(LABELS) - 1)
    features = {"noise_sigma": 0.02, "luma_mean": 0.5, "mscn_var": 0.3} if method == "selector" else {}
    probabilities = {name: confidence if name == label else rest for name in LABELS}
    return Run(method, label, list(LABELS).index(label), probabilities, np.zeros((8, 8, 3), dtype=np.uint8), action, 1.0, 1.0, features)


def saved() -> evidence.Saved:
    return evidence.Saved([_resolve(path) for path in CONFIG["samples"]["test_predictions"]], _resolve(CONFIG["mendeley"]["predictions"]))


def test_samples_come_from_test_split_only(tmp_path, monkeypatch):
    monkeypatch.setattr(evidence, "ROOT", tmp_path)
    for name in ("a", "b", "c"):
        (tmp_path / f"{name}.jpg").write_bytes(b"")
    (tmp_path / "m.csv").write_text(f"image_path,class_name,group_id,split\na.jpg,{A},0,test\nb.jpg,{A},1,train\nc.jpg,{B},2,val\nmat.jpg,{B},3,test\n", encoding="utf-8")
    config = {"manifest": "m.csv", "image_root": ".", "split": "test"}
    assert [(item.key, item.label) for item in evidence.load_durian(config)] == [("a.jpg", A)]
    assert evidence.load_durian({**config, "manifest": "khong_co.csv"}) == []


def test_mendeley_keeps_only_evaluated_images(tmp_path, monkeypatch):
    monkeypatch.setattr(evidence, "ROOT", tmp_path)
    folder = tmp_path / "anh" / "Leaf_Algal"
    folder.mkdir(parents=True)
    for name in ("trong.jpg", "ngoai.jpg"):
        (folder / name).write_bytes(b"")
    np.savez(tmp_path / "p.npz", paths=np.array(["test/Leaf_Algal/trong.jpg"]))
    config = {"image_root": "anh", "predictions": "p.npz", "class_map": {"Leaf_Algal": A}}
    assert [(item.key, item.label) for item in evidence.load_mendeley(config)] == [("test/Leaf_Algal/trong.jpg", A)]
    assert evidence.load_mendeley({**config, "image_root": "khong_co"}) == []


def test_draw_is_balanced_and_filters_by_class():
    samples = [evidence.Sample(f"{name}{k}", name, f"{name}{k}") for name in LABELS for k in range(10)]
    assert set(Counter(item.label for item in evidence.draw(samples, evidence.ALL, 15, random.Random(0))).values()) == {3}
    assert {item.label for item in evidence.draw(samples, A, 6, random.Random(0))} == {A}


def test_every_family_and_method_has_saved_test_accuracy():
    store = saved()
    for family in demo.NAMES:
        for _, level in demo.LEVELS:
            for method in METHODS.values():
                assert store.accuracy("durian", demo.condition_name(family, level), method)[1] == 888
    assert store.accuracy("durian", "blur_s3", METHODS["none"]) == (634, 888)
    assert store.accuracy("durian", "blur_s3", METHODS["selector"]) == (672, 888)


def test_mendeley_accuracy_exists_only_for_clean_images():
    store = saved()
    assert all(store.accuracy("mendeley", "clean", method)[1] == 1676 for method in METHODS.values())
    assert store.accuracy("mendeley", "blur_s3", METHODS["none"]) is None
    assert store.accuracy("own", "clean", METHODS["none"]) is None


def test_new_families_match_locked_config():
    config = yaml.safe_load(_resolve(CONFIG["unseen_corruption_config"]).read_text(encoding="utf-8"))
    assert set(demo.NEW_FAMILIES) == set(config["families"]) and not set(demo.NEW_FAMILIES) & set(demo.FAMILIES)


def page(truth, runs, proof=None):
    rules = RuleSelector.from_dict(json.loads(_resolve(CONFIG["selector"]["calibrated"]).read_text(encoding="utf-8"))["selector"]).rules
    return views.results(runs, truth, LABELS, {"reference": "a.pt", "degradation": "b.pt"}, rules, proof or {}, "Mờ, mức nặng", "888 ảnh", 0.69)


def test_unknown_label_never_claims_correctness():
    text = page(None, [run("none", A, confidence=0.5)])
    assert "✓ đúng" not in text and "✗ sai" not in text and "nên chụp lại" in text


def test_results_show_every_class_rule_and_saved_comparison():
    proof = {"selector": {"accuracy": (672, 888), "saved": 1}}
    text = page(A, [run("selector", A, "bilateral_wide")], proof)
    assert all(name in text for name in LABELS.values())
    assert "Luật 1: ảnh bị nhiễu: <b>khớp" in text and "không xét, luật trước đã khớp" in text
    assert "75,7% (672/888)" in text and "✗ KHÁC" in text


def test_theme_survives_gradio_comparison_at_launch():
    # `launch` so theme với các theme có sẵn khi bật analytics, font sai kiểu sẽ lỗi ở đây.
    assert demo.theme().to_dict() != demo.gr.themes.Default().to_dict()
