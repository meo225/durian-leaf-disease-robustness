import json

import numpy as np
import pandas as pd
import pytest
import yaml
from PIL import Image

from src.data import splits
from src.evaluation import replication as P
from src.evaluation import robustness_v2 as R
from src.training import run_control as C

CLASSES = ["Leaf_A", "Leaf_B", "Leaf_C"]


def _settings(tmp_path=None, **override):
    settings = yaml.safe_load(open(P.SETTINGS_PATH, encoding="utf-8"))
    settings["dataset"]["classes"] = CLASSES
    settings["dataset"]["expected_counts"] = {name: 20 for name in CLASSES}
    for key, value in override.items():
        settings[key] = {**settings[key], **value} if isinstance(value, dict) else value
    return settings


def _dataset(tmp_path, per_class=20, size=24):
    """Ảnh nhiễu ngẫu nhiên, mỗi lớp một thư mục (tên khác hoa thường để thử chuẩn hóa tên), cộng một thư mục lạ bị bỏ qua."""
    root = tmp_path / "data" / "Durian dataset v4"
    rng = np.random.default_rng(0)
    for name in ("leaf_a", "Leaf B", "LEAF-C", "Notes"):
        folder = root / name
        folder.mkdir(parents=True)
        for i in range(per_class if name != "Notes" else 2):
            Image.fromarray(rng.integers(0, 256, (size, size, 3), dtype=np.uint8)).save(folder / f"{i:03d}.png")
    return root


# --- cấu hình --------------------------------------------------------------------------------------------------------------------------


def test_default_settings_are_valid():
    settings = P.load_settings()
    assert settings["task"] == "6.2b" and len(settings["dataset"]["classes"]) == 6
    assert settings["reference"]["arm"] in settings["training"]["arms"]


@pytest.mark.parametrize("change", [
    {"task": "6.2"},
    {"training": {"arms": ["baseline", "degradation"]}},
    {"training": {"name_prefix": ""}},
    {"reference": {"seed": 99}},
    {"eligibility": {"max_cross_duplicate_share": 1.5}},
])
def test_settings_refuse_inconsistent_values(tmp_path, change):
    path = tmp_path / "rep.yaml"
    path.write_text(yaml.safe_dump(_settings(**change), allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError):
        P.load_settings(path)


# --- bước 0 ----------------------------------------------------------------------------------------------------------------------------


def test_list_and_find_dataset_match_folders_by_normalized_name(tmp_path):
    root = _dataset(tmp_path)
    settings = _settings()
    frame = P.list_dataset(root, settings)
    assert len(frame) == 60 and set(frame["class_name"]) == set(CLASSES)
    assert frame.groupby("class_name")["label"].first().to_dict() == {"Leaf_A": 0, "Leaf_B": 1, "Leaf_C": 2}
    assert P.find_dataset_root(tmp_path, settings) == root
    with pytest.raises(ValueError):
        P.find_dataset_root(tmp_path, _settings(dataset={"expected_counts": {name: 21 for name in CLASSES}}))


def test_find_dataset_merges_train_val_test_splits(tmp_path):
    base = tmp_path / "v4" / "Durian_Leaf_Diseases"
    for split, count in (("train", 3), ("val", 1), ("test", 1)):
        for name in CLASSES:
            (base / split / name).mkdir(parents=True)
            for index in range(count):
                Image.new("RGB", (16, 16), (index * 40, 90, 30)).save(base / split / name / f"{index}.png")
    settings = _settings(dataset={"expected_counts": {name: 5 for name in CLASSES}})
    assert P.find_dataset_root(tmp_path, settings) == base
    frame = P.list_dataset(base, settings)
    assert len(frame) == 15 and P.count_table(frame, settings)["ok"].all()
    assert {path.split("/")[0] for path in frame["image_path"]} == {"train", "val", "test"}


def test_hashes_group_near_duplicates_including_flips(tmp_path):
    root = _dataset(tmp_path, per_class=4, size=32)
    first = root / "leaf_a" / "000.png"
    with Image.open(first) as image:
        image.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(root / "leaf_a" / "flip.png")
        image.save(root / "Leaf B" / "copy.png")
    frame = P.list_dataset(root, _settings())
    plain, flipped = P.hashes(root, frame, workers=2)
    pairs = P.within_pairs(plain, flipped, 5)
    groups = P.group_ids(len(frame), pairs)
    index = {path: i for i, path in enumerate(frame["image_path"])}
    same = {groups[index["leaf_a/000.png"]], groups[index["leaf_a/flip.png"]], groups[index["Leaf B/copy.png"]]}
    assert len(same) == 1
    assert len(set(groups)) == len(frame) - 2


def test_make_split_keeps_groups_together_and_covers_every_split():
    rng = np.random.default_rng(1)
    frame = pd.DataFrame({"label": np.repeat([0, 1, 2], 100), "class_name": np.repeat(CLASSES, 100)})
    groups = np.arange(300) // 2
    rng.shuffle(groups)
    split = P.make_split(frame, groups, _settings())
    assert set(split) == {"train", "val", "test"}
    assert pd.Series(split.values).groupby(groups).nunique().max() == 1
    shares = split.value_counts(normalize=True)
    assert 0.15 < shares["test"] < 0.25 and 0.05 < shares["val"] < 0.15


def test_eligibility_checks_class_size_and_cross_duplicate_share():
    frame = pd.DataFrame({"class_name": ["Leaf_A"] * 150 + ["Leaf_B"] * 150 + ["Leaf_C"] * 150})
    settings = _settings()
    assert P.eligibility(frame, 0, settings)["eligible"]
    small = P.eligibility(frame.iloc[:350], 0, settings)
    assert not small["eligible"] and "Leaf_C" in small["reasons"][0]
    leaky = P.eligibility(frame, 100, settings)
    assert not leaky["eligible"] and leaky["cross_duplicate_share"] == pytest.approx(100 / 550)


def test_written_manifest_is_read_by_get_split_through_the_env_variable(tmp_path, monkeypatch):
    frame = pd.DataFrame({
        "image_path": [f"Leaf_A/{i}.png" for i in range(10)], "class_name": ["Leaf_A"] * 10, "group_id": range(10),
        "split": ["train"] * 6 + ["val"] * 2 + ["test"] * 2,
    })
    manifest, meta = P.write_manifest(frame, tmp_path / "manifest", {"task": "6.2b"})
    assert json.loads(meta.read_text(encoding="utf-8"))["split_counts"] == {"test": 2, "train": 6, "val": 2}
    monkeypatch.setenv(splits.MANIFEST_DIR_ENV, str(tmp_path / "manifest"))
    monkeypatch.delenv("FINAL_EVAL", raising=False)
    assert splits.manifest_paths()[0] == manifest
    assert len(splits.get_split("train")) == 6 and len(splits.get_split("val")) == 2
    with pytest.raises(PermissionError):
        splits.get_split("test")
    # Sửa manifest sau khi khóa thì sha256 không khớp.
    manifest.write_text(manifest.read_text(encoding="utf-8") + "Leaf_A/x.png,Leaf_A,99,train\n", encoding="utf-8")
    with pytest.raises(ValueError):
        splits.get_split("train")
    override = P.pipeline_override({**_settings(), "split": {"manifest_dir": str(tmp_path / "manifest")}})
    assert override["num_classes"] == 3 and override["expected_train_count"] == 6


def test_default_manifest_is_used_without_the_env_variable(monkeypatch):
    monkeypatch.delenv(splits.MANIFEST_DIR_ENV, raising=False)
    assert splits.manifest_paths() == (splits.MANIFEST_PATH, splits.META_PATH)


def test_run_control_rejects_overrides_outside_data_and_classes():
    with pytest.raises(ValueError, match="pipeline_override"):
        C.run("configs/controls/baseline.yaml", 42, require_gpu=False, pipeline_override={"image_size": 256})
    with pytest.raises(ValueError, match="num_classes"):
        C.run("configs/controls/baseline.yaml", 42, require_gpu=False, pipeline_override={"classes": ["a", "b"], "num_classes": 3})


# --- bảng và kết luận lặp lại ------------------------------------------------------------------------------------------------------------


NAMES = ["blur_s1", "blur_s2", "blur_s3", "noise_s1", "noise_s2", "noise_s3", "jpeg_s1", "jpeg_s2", "jpeg_s3"]


def _matrix(labels, accuracy_by_row, seed=0):
    rng = np.random.default_rng(seed)
    return np.stack([np.where(rng.random(len(labels)) < a, labels, (labels + 1) % 3) for a in accuracy_by_row]).astype(np.int64)


def _inputs(selector_gain=True, geometric_better=False):
    labels = np.arange(300) % 3
    none = _matrix(labels, [0.97, 0.6, 0.5, 0.4, 0.8, 0.75, 0.7, 0.9, 0.85, 0.8], 1)
    fixed = none.copy()
    if selector_gain:
        fixed[1:4] = _matrix(labels, [0.95, 0.95, 0.95], 2)
    reference = {"none": none, "selector": fixed, "oracle_family": fixed, "oracle_condition": fixed, "oracle_image": fixed,
                 "action:unsharp_strong": fixed, "action:bilateral_wide": none}
    retrained = {
        "baseline": {42: none},
        "trivialaugment": {42: _matrix(labels, [0.97, 0.8, 0.75, 0.7, 0.88, 0.85, 0.82, 0.93, 0.9, 0.88], 3)},
        "degradation": {42: _matrix(labels, [0.97, 0.95, 0.94, 0.93, 0.95, 0.94, 0.93, 0.96, 0.95, 0.94], 4)},
        "trivialaugment_geometric": {42: _matrix(labels, [0.97] + ([0.95] * 9 if geometric_better else [0.6, 0.5, 0.4, 0.8, 0.75, 0.7, 0.9, 0.85, 0.8]), 5)},
    }
    settings = {**_settings(), "statistics": {"bootstrap_resamples": 200, "bootstrap_seed": 1, "k": 2.5, "clean_tolerance": 0.005}}
    return labels, reference, retrained, settings


def test_build_tables_use_bootstrap_rule_with_one_seed():
    labels, reference, retrained, settings = _inputs()
    tables = P.build_tables(labels, NAMES, CLASSES, reference, retrained, settings)
    comparison = tables["retrained_comparison"]
    assert set(comparison["rule"]) == {"bootstrap theo ảnh"}
    overall = comparison[comparison["family"] == R.ALL_FAMILIES].set_index("pair")
    assert overall.loc["degradation − baseline", "decisive"] and overall.loc["degradation − baseline", "delta"] > 0
    degradation = tables["family_degradation"].set_index("family")["degradation"]
    assert degradation["blur"] > degradation["noise"] > degradation["jpeg"]


def test_build_tables_use_sd_rule_with_several_seeds():
    labels, reference, retrained, settings = _inputs()
    retrained = {arm: {seed: _matrix(labels, [0.97] + [0.6 + 0.1 * i] * 9, seed + i) for seed in (42, 43, 44)}
                 for i, arm in enumerate(("baseline", "trivialaugment", "degradation"))}
    tables = P.build_tables(labels, NAMES, CLASSES, reference, retrained, settings)
    assert set(tables["retrained_comparison"]["rule"]) == {"2.5 SD seed"}


def test_replication_table_scores_each_expectation():
    labels, reference, retrained, settings = _inputs()
    tables = P.build_tables(labels, NAMES, CLASSES, reference, retrained, settings)
    durian = {"blur": 0.3, "noise": 0.2, "jpeg": 0.1}
    table = P.replication_table(tables, settings, durian).set_index("kỳ vọng")
    assert list(table.index) == ["K1", "K2", "K3", "K4", "K5"]
    assert table.loc["K1", "kết quả"] in (P.REPLICATED, P.PARTIAL)
    # unsharp_strong có lợi ở blur, nằm trong evidence của configs/selector.yaml, nhưng cũng hơn không xử lý ở trung bình.
    assert table.loc["K2", "kết quả"] == P.NOT_REPLICATED
    assert table.loc["K3", "kết quả"] == P.REPLICATED
    assert table.loc["K4", "kết quả"] == P.REPLICATED
    assert table.loc["K5", "kết quả"] == P.REPLICATED


def test_replication_table_marks_failures_and_missing_arms():
    labels, reference, retrained, settings = _inputs(selector_gain=False, geometric_better=True)
    tables = P.build_tables(labels, NAMES, CLASSES, reference, retrained, settings)
    table = P.replication_table(tables, settings, {"blur": 0.1, "noise": 0.2, "jpeg": 0.3}).set_index("kỳ vọng")
    assert table.loc["K1", "kết quả"] == P.NOT_REPLICATED
    assert table.loc["K2", "kết quả"] == P.REPLICATED
    assert table.loc["K3", "kết quả"] == P.NOT_REPLICATED
    assert table.loc["K5", "kết quả"] == P.NOT_REPLICATED
    del retrained["trivialaugment_geometric"]
    tables = P.build_tables(labels, NAMES, CLASSES, reference, retrained, settings)
    assert P.replication_table(tables, settings, {"blur": 0.3, "noise": 0.2, "jpeg": 0.1}).set_index("kỳ vọng").loc["K5", "kết quả"] == P.NOT_MEASURED


def test_durian_family_degradation_reads_the_4_2_table():
    values = P.durian_family_degradation(P.load_settings())
    assert len(values) == 14 and all(isinstance(v, float) for v in values.values())
