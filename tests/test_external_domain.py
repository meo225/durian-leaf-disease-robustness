import numpy as np
import pandas as pd
import pytest
import torch
import yaml
from PIL import Image
from sklearn.metrics import f1_score

from src.data.quality_audit import dhash, flip_horizontal
from src.evaluation import external_domain as X
from src.selector.calibrate import CLEAN, CalibrationTable
from src.selector.features import FEATURES
from src.selector.rules import Clause, Rule, RuleSelector
from tests.selector_helpers import ACTIONS, scene

CLASSES = ["ALGAL_LEAF_SPOT", "ALLOCARIDARA_ATTACK", "HEALTHY_LEAF", "LEAF_BLIGHT", "PHOMOPSIS_LEAF_SPOT"]


def _settings(**counts):
    settings = X.load_settings()
    if counts:
        settings["external"]["expected_counts"] = {**{name: 0 for name in settings["external"]["class_map"]}, **counts}
    return settings


def _write_dataset(root, counts, size=(40, 40)):
    for folder, count in counts.items():
        (root / folder).mkdir(parents=True, exist_ok=True)
        for index in range(count):
            Image.new("RGB", size, (index * 20 % 255, 80, 120)).save(root / folder / f"{index}.jpg")


# --- cấu hình ----------------------------------------------------------------------------------------------------------------------------


def test_default_settings_keep_four_classes_and_drop_two():
    settings = X.load_settings()
    assert [CLASSES[i] for i in X.present_indices(settings, CLASSES)] == ["ALGAL_LEAF_SPOT", "HEALTHY_LEAF", "LEAF_BLIGHT", "PHOMOPSIS_LEAF_SPOT"]
    assert [CLASSES[i] for i in X.present_indices(settings, CLASSES, settings["external"]["sensitivity_drop"])] == [
        "ALGAL_LEAF_SPOT", "HEALTHY_LEAF", "PHOMOPSIS_LEAF_SPOT"]
    assert sum(settings["external"]["expected_counts"].values()) == 2595


@pytest.mark.parametrize("change", [
    lambda s: s.update(in_domain_split="test"),
    lambda s: s["external"]["class_map"].update(Leaf_Algal="ALGAE"),
    lambda s: s["external"]["class_map"].update(Leaf_Blight="ALGAL_LEAF_SPOT"),
    lambda s: s["external"]["expected_counts"].pop("Leaf_Rhizoctonia"),
    lambda s: s["external"].update(sensitivity_drop=["Leaf_Rhizoctonia"]),
])
def test_settings_refuse_rule_breaking_configs(tmp_path, change):
    settings = yaml.safe_load(open(X.SETTINGS_PATH, encoding="utf-8"))
    change(settings)
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(settings, allow_unicode=True), encoding="utf-8")
    with pytest.raises((ValueError, PermissionError)):
        X.load_settings(path, CLASSES)


def test_normalize_class_ignores_case_separators_and_leaf_prefix():
    assert X.normalize_class("Leaf_Algal") == X.normalize_class("leaf algal") == X.normalize_class("ALGAL") == "algal"
    assert X.normalize_class("Leaf") == "leaf"


# --- tìm và đọc bộ ngoài -----------------------------------------------------------------------------------------------------------------


def test_find_root_lists_images_and_checks_counts(tmp_path):
    counts = {"Leaf_Algal": 2, "leaf blight": 1, "Leaf_Healthy": 2, "Leaf_Phomopsis": 1, "Leaf_Colletotrichum": 1, "Leaf_Rhizoctonia": 1}
    _write_dataset(tmp_path / "zip" / "Durian Leaf", counts)
    settings = _settings(Leaf_Algal=2, Leaf_Blight=1, Leaf_Healthy=2, Leaf_Phomopsis=1, Leaf_Colletotrichum=1, Leaf_Rhizoctonia=1)
    root = X.find_dataset_root(tmp_path, settings, CLASSES)
    assert root.name == "Durian Leaf"
    frame = X.list_images(root, settings, CLASSES)
    assert len(frame) == 8 and (frame["label"] == -1).sum() == 2
    assert set(frame.loc[frame["source_class"] == "Leaf_Blight", "target"]) == {"LEAF_BLIGHT"}
    assert X.check_counts(frame, settings)["ok"].all()


def test_find_root_merges_train_val_test_splits(tmp_path):
    names = ["Leaf_Algal", "Leaf_Blight", "Leaf_Healthy", "Leaf_Phomopsis", "Leaf_Colletotrichum", "Leaf_Rhizoctonia"]
    base = tmp_path / "v4" / "Durian_Leaf_Diseases"
    for split, count in (("train", 3), ("val", 1), ("test", 1)):
        _write_dataset(base / split, {name: count for name in names})
    settings = _settings(**{name: 5 for name in names})
    root = X.find_dataset_root(tmp_path, settings, CLASSES)
    assert root == base
    frame = X.list_images(root, settings, CLASSES)
    assert len(frame) == 30 and X.check_counts(frame, settings)["ok"].all()
    assert {path.split("/")[0] for path in frame["path"]} == {"train", "val", "test"}
    assert all((root / path).is_file() for path in frame["path"])


def test_count_mismatch_stops_and_names_an_excluded_source(tmp_path):
    _write_dataset(tmp_path, {"Leaf_Algal": 1, "Leaf_Blight": 1, "Leaf_Healthy": 1, "Leaf_Phomopsis": 1, "Leaf_Colletotrichum": 1, "Leaf_Rhizoctonia": 1})
    settings = _settings(Leaf_Algal=5)
    settings["excluded_sources"] = [{"name": "bộ bị loại", "images": 6}]
    frame = X.list_images(tmp_path, settings, CLASSES)
    with pytest.raises(ValueError, match="bộ bị loại"):
        X.check_counts(frame, settings)
    with pytest.raises(ValueError):
        X.find_dataset_root(tmp_path, settings, CLASSES)


def test_load_image_crops_to_square_and_resizes(tmp_path):
    Image.new("RGB", (300, 200), (10, 200, 30)).save(tmp_path / "wide.png")
    image = X.load_image(tmp_path / "wide.png", 224)
    assert image.dtype == torch.uint8 and image.shape == (3, 224, 224)
    assert int(image[1].float().mean()) == 200


def test_external_cache_serves_only_clean(tmp_path):
    _write_dataset(tmp_path, {"Leaf_Algal": 2, "Leaf_Healthy": 1})
    frame = pd.DataFrame({"path": ["Leaf_Algal/0.jpg", "Leaf_Algal/1.jpg", "Leaf_Healthy/0.jpg"], "label": [0, 0, 2]})
    cache = X.ExternalImageCache(frame, tmp_path, {"image_size": 224, "classes": CLASSES}, {}, workers=2)
    assert len(cache) == 3 and cache.get("clean").shape == (3, 3, 224, 224)
    with pytest.raises(KeyError):
        cache.get("blur_s1")


# --- trùng ảnh -----------------------------------------------------------------------------------------------------------------------------


def test_near_duplicates_catch_copies_and_mirrors_but_not_other_images(tmp_path):
    images = [Image.fromarray((scene(seed).permute(1, 2, 0).numpy() * 255).astype(np.uint8)) for seed in range(3)]
    inventory = pd.DataFrame({
        "relative_path": ["a.jpg", "b.jpg"], "split": ["train", "test"],
        "dhash": [f"{dhash(images[0]):016x}", f"{dhash(images[1]):016x}"], "dhash_flip": [f"{dhash(flip_horizontal(images[0])):016x}", f"{dhash(flip_horizontal(images[1])):016x}"],
    })
    for name, image in {"copy.png": images[0], "mirror.png": flip_horizontal(images[1]), "other.png": images[2]}.items():
        image.save(tmp_path / name)
    hashes = X.image_hashes([tmp_path / "copy.png", tmp_path / "mirror.png", tmp_path / "other.png"])
    matches = X.near_duplicates(hashes, inventory, max_hamming=5)
    assert dict(zip(matches["external_index"], matches["durian_path"])) == {0: "a.jpg", 1: "b.jpg"}


# --- thước đo --------------------------------------------------------------------------------------------------------------------------------


def test_present_macro_f1_matches_sklearn_and_counts_absent_predictions_as_errors():
    rng = np.random.default_rng(0)
    present = [0, 2, 3, 4]
    labels = rng.choice(present, 200)
    predictions = np.where(rng.random(200) < 0.7, labels, rng.integers(0, 5, 200))
    expected = f1_score(labels, predictions, labels=present, average="macro", zero_division=0)
    assert X.present_macro_f1(labels, predictions, 5, present)[0] == pytest.approx(expected)
    summary = X.summarize(labels, predictions, CLASSES, present)
    assert summary["absent_share"] == pytest.approx((predictions == 1).mean())
    perfect = X.summarize(labels, labels, CLASSES, present)
    assert perfect["macro_f1"] == perfect["balanced_accuracy"] == perfect["accuracy"] == 1.0


def _external_table(images=60):
    labels = np.array([0, 2, 3, 4] * (images // 4))
    features = np.random.default_rng(0).uniform(0.2, 0.8, size=(1, images, len(FEATURES))).astype(np.float32)
    features[0, : images // 2, FEATURES.index("sharpness")] = 0.05
    predictions = np.stack([labels.copy() for _ in ACTIONS])[:, None, :].astype(np.int8)
    predictions[0, 0, : images // 2] = 1
    return CalibrationTable([CLEAN], [CLEAN], list(ACTIONS), features, predictions, None, labels, [f"{i}.jpg" for i in range(images)], CLASSES)


def test_reference_systems_apply_the_selector_and_pick_an_oracle_action():
    table = _external_table()
    selector = RuleSelector([Rule("blur", (Clause("sharpness", "<=", 0.1),), "unsharp_strong")], default="keep")
    systems = X.reference_systems(table, selector, [0, 2, 3, 4])
    assert set(systems) == {"none", "selector", X.ORACLE, *(f"action:{name}" for name in ACTIONS[1:])}
    assert (systems["selector"] == table.labels).all() and (systems["none"][:30] == 1).all()
    assert (systems[X.ORACLE] == table.labels).all()


def test_build_tables_compares_systems_and_arms_on_the_same_images():
    rng = np.random.default_rng(1)
    present = [0, 2, 3, 4]
    labels = np.array(present * 50)
    in_labels = np.array(present * 20)

    def noisy(base, accuracy, seed):
        local = np.random.default_rng(seed)
        return np.where(local.random(len(base)) < accuracy, base, local.choice(5, len(base)))

    keys = [(X.REFERENCE, "none", 42), (X.REFERENCE, "selector", 42), (X.SIDE_CHECK, "none", 42), (X.SIDE_CHECK, "selector", 42)]
    keys += [(X.RETRAINED, arm, seed) for arm in X.THREE_SEED_ARMS for seed in (42, 43, 44)] + [(X.RETRAINED, arm, 42) for arm in X.SINGLE_SEED_ARMS]
    accuracy = {"baseline": 0.5, "degradation": 0.55, "trivialaugment": 0.8}
    external = {key: noisy(labels, accuracy.get(key[1], 0.6), int(rng.integers(1e6))) for key in keys}
    inside = {key: noisy(in_labels, 0.95, int(rng.integers(1e6))) for key in keys}
    settings = X.load_settings()
    tables = X.build_tables(labels, CLASSES, present, external, in_labels, inside, settings, [0, 2, 4])

    scores = tables["scores"]
    assert len(scores) == len(keys) and (scores["gap"] > 0).all()
    vs = tables["systems_vs_none"]
    assert set(vs["model"]) == {X.REFERENCE, X.SIDE_CHECK} and set(vs["đo trên"]) == {"chính", "độ nhạy"}
    comparison = tables["retrained_comparison"].query("`đo trên` == 'chính'").set_index("pair")
    assert comparison.loc["trivialaugment − baseline", "delta"] > 0.2
    assert set(tables["retrained_vs_baseline_ci"]["system"]) == {"degradation", "trivialaugment", *X.SINGLE_SEED_ARMS}
    assert set(tables["per_class_recall"]["class"]) == {CLASSES[c] for c in present}
    shares = tables["confusion"].groupby(["model", "system", "seed", "true"])["share"].sum()
    assert np.allclose(shares, 1.0)
