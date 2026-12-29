import io
import json

import numpy as np
import pandas as pd
import pytest
import torch
import yaml
from PIL import Image

from src.data import splits
from src.evaluation import external_domain as X
from src.evaluation import external_domain_v2 as V

CLASSES = ["ALGAL_LEAF_SPOT", "ALLOCARIDARA_ATTACK", "HEALTHY_LEAF", "LEAF_BLIGHT", "PHOMOPSIS_LEAF_SPOT"]


def _image(size=224, seed=0):
    rng = np.random.default_rng(seed)
    base = np.linspace(0, 255, size * size * 3).reshape(size, size, 3)
    return torch.from_numpy(np.clip(base + rng.normal(0, 25, base.shape), 0, 255).astype(np.uint8)).permute(2, 0, 1).contiguous()


# --- cấu hình ----------------------------------------------------------------------------------------------------------------------------


def test_default_settings_load_and_keep_v1_rules():
    settings = V.load_settings()
    assert settings["base"]["external"]["doi"] == "10.17632/pxzvksbwnj.4"
    assert settings["forward"]["conditions"] == ["original", "matched"]
    assert settings["matched"] == {**settings["matched"], "image_size": 224, "jpeg_quality": 75, "subsampling": "4:2:0"}


@pytest.mark.parametrize("change", [
    {"reverse": {"classes": ["Leaf_Algal", "Leaf_Colletotrichum"]}},
    {"reverse": {"name_prefix": "rep_"}},
    {"reverse": {"arm": "degradation"}},
    {"forward": {"conditions": ["matched"]}},
    {"matched": {"subsampling": "4:1:1"}},
])
def test_settings_reject_inconsistent_changes(tmp_path, change):
    settings = yaml.safe_load((V.ROOT / V.SETTINGS_PATH).read_text(encoding="utf-8"))
    for section, values in change.items():
        settings[section] = {**settings[section], **values}
    path = tmp_path / "v2.yaml"
    path.write_text(yaml.safe_dump(settings, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError):
        V.load_settings(path)


# --- điều kiện lưu ảnh -------------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("quality", [30, 75, 95])
def test_quality_estimate_recovers_pillow_quality(quality):
    data = V.encode_jpeg(_image(), quality, "4:2:0")
    with Image.open(io.BytesIO(data)) as image:
        assert V.estimate_jpeg_quality(image) == quality
        assert V._subsampling_name(image) == "4:2:0"


def test_quality_estimate_is_none_for_png():
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8)).save(buffer, format="PNG")
    with Image.open(io.BytesIO(buffer.getvalue())) as image:
        assert V.estimate_jpeg_quality(image) is None


def test_roundtrip_keeps_shape_and_changes_pixels_less_at_high_quality():
    image = _image()
    low, high = V.jpeg_roundtrip(image, 30, "4:2:0"), V.jpeg_roundtrip(image, 95, "4:2:0")
    assert low.shape == high.shape == image.shape and low.dtype == torch.uint8
    error = lambda other: (other.float() - image.float()).abs().mean()
    assert error(high) < error(low)


def test_match_images_requires_target_size():
    with pytest.raises(ValueError):
        V.match_images(torch.zeros(2, 3, 100, 100, dtype=torch.uint8), {"image_size": 224, "jpeg_quality": 75, "subsampling": "4:2:0"})


def test_matched_cache_keeps_labels_and_order():
    images = torch.stack([_image(seed=i) for i in range(3)])
    original = V.CachedImages(images, np.array([0, 2, 4]), ["a", "b", "c"], CLASSES)
    matched = V.matched_cache(original, {"image_size": 224, "jpeg_quality": 75, "subsampling": "4:2:0"}, workers=2)
    assert matched.paths == ["a", "b", "c"] and matched.labels.tolist() == [0, 2, 4]
    assert torch.equal(matched.get("clean")[1], V.jpeg_roundtrip(images[1], 75, "4:2:0"))
    with pytest.raises(KeyError):
        matched.get("blur_s1")


def test_profile_and_check(tmp_path):
    for index in range(4):
        (tmp_path / f"{index}.jpg").write_bytes(V.encode_jpeg(_image(seed=index), 75, "4:2:0"))
    summary = V.profile_summary(V.jpeg_profile(sorted(tmp_path.glob("*.jpg"))), "test")
    assert summary["size"] == "224×224" and summary["quality"] == 75 and summary["quality_share"] == 1.0
    matched = {"image_size": 224, "jpeg_quality": 75, "subsampling": "4:2:0", "max_quality_gap": 3}
    V.check_matched_profile(summary, matched)
    with pytest.raises(ValueError):
        V.check_matched_profile({**summary, "quality": 90}, matched)
    with pytest.raises(ValueError):
        V.check_matched_profile({**summary, "size": "400×400"}, matched)


def test_written_copies_are_single_encoded_at_locked_quality(tmp_path):
    source = tmp_path / "src" / "train" / "Leaf_Algal"
    source.mkdir(parents=True)
    Image.fromarray(_image(400).permute(1, 2, 0).numpy()).save(source / "x.jpg", quality=95)
    frame = pd.DataFrame({"image_path": ["train/Leaf_Algal/x.jpg"]})
    matched = {"image_size": 224, "jpeg_quality": 75, "subsampling": "4:2:0"}
    assert V.write_matched_copies(tmp_path / "src", frame, tmp_path / "dst", matched, {"exif_transpose": True, "center_crop_square": True}) == 1
    with Image.open(tmp_path / "dst/train/Leaf_Algal/x.jpg") as image:
        assert image.size == (224, 224) and V.estimate_jpeg_quality(image) == 75
    # Giải nén bản trên đĩa phải cho đúng ảnh `matched` dựng trong bộ nhớ từ ảnh `original` của v1.
    original = X.load_image(source / "x.jpg", 224)
    on_disk = torch.from_numpy(np.asarray(Image.open(tmp_path / "dst/train/Leaf_Algal/x.jpg").convert("RGB")).copy()).permute(2, 0, 1)
    assert torch.equal(on_disk, V.jpeg_roundtrip(original, 75, "4:2:0"))


# --- chiều ngược -------------------------------------------------------------------------------------------------------------------------


def test_reverse_manifest_keeps_replication_split_for_four_classes():
    settings = V.load_settings()
    frame = V.reverse_manifest(settings)
    source = pd.read_csv(V.ROOT / settings["reverse"]["source_manifest"] / "split_manifest.csv")
    source = source[source["class_name"].isin(settings["reverse"]["classes"])]
    assert len(frame) == len(source) == 1676
    merged = frame.merge(source, on="image_path", suffixes=("", "_source"))
    assert (merged["split"] == merged["split_source"]).all() and (merged["group_id"] == merged["group_id_source"]).all()
    assert set(frame["class_name"]) == set(settings["reverse"]["classes"])


def test_committed_reverse_manifest_matches_rebuild_and_sha():
    settings = V.load_settings()
    folder = V.ROOT / settings["reverse"]["manifest_dir"]
    committed = pd.read_csv(folder / "split_manifest.csv")
    pd.testing.assert_frame_equal(committed, V.reverse_manifest(settings).reset_index(drop=True))
    meta = json.loads((folder / "split_meta.json").read_text(encoding="utf-8"))
    assert meta["manifest_sha256"] == splits._compute_sha256(folder / "split_manifest.csv")
    override = V.reverse_pipeline_override(settings)
    assert override["num_classes"] == 4 and override["expected_train_count"] + override["expected_val_count"] + meta["split_counts"]["test"] == 1676


def test_manifest_env_restores_previous_value(monkeypatch):
    monkeypatch.setenv(splits.MANIFEST_DIR_ENV, "before")
    with V.manifest_env("inside"):
        assert splits.os.environ[splits.MANIFEST_DIR_ENV] == "inside"
    assert splits.os.environ[splits.MANIFEST_DIR_ENV] == "before"
    monkeypatch.delenv(splits.MANIFEST_DIR_ENV)
    with V.manifest_env("inside"):
        pass
    assert splits.MANIFEST_DIR_ENV not in splits.os.environ


def test_label_lookup_maps_reverse_and_replication_classes():
    class_map = V.load_settings()["base"]["external"]["class_map"]
    four = V.label_lookup(["Leaf_Algal", "Leaf_Blight", "Leaf_Healthy", "Leaf_Phomopsis"], class_map, CLASSES)
    assert four.tolist() == [0, 3, 2, 4]
    six = V.label_lookup(["Leaf_Algal", "Leaf_Blight", "Leaf_Colletotrichum", "Leaf_Healthy", "Leaf_Phomopsis", "Leaf_Rhizoctonia"], class_map, CLASSES)
    assert six.tolist() == [0, 3, 5, 2, 4, 5]
    assert V.to_durian(np.array([2, 5, 0]), six).tolist() == [5, 5, 0]
    with pytest.raises(ValueError):
        V.to_durian(np.array([6]), six)


# --- thước đo ----------------------------------------------------------------------------------------------------------------------------


def test_health_split_separates_two_error_levels():
    # nhãn: 2 lá khỏe, 4 lá bệnh; một lá bệnh bị gọi là khỏe, hai lá bệnh gọi đúng tên, một lá bệnh gọi sai tên.
    labels = np.array([2, 2, 0, 0, 3, 4])
    predictions = np.array([2, 0, 2, 0, 3, 3])
    out = V.health_split(labels, predictions, healthy=2)
    assert out["healthy_recall"] == pytest.approx(0.5)
    assert out["healthy_precision"] == pytest.approx(0.5)
    assert out["disease_called_healthy"] == pytest.approx(0.25)
    assert out["disease_type_accuracy"] == pytest.approx(2 / 3)


def test_score_row_with_absent_class_counts_absent_predictions_as_wrong():
    classes = V.scoring_classes(CLASSES)
    labels = np.array([0, 2, 3, 4])
    predictions = np.array([0, 2, 5, 4])
    row = V.score_row(labels, predictions, classes, [0, 2, 3, 4], healthy=2)
    assert row["absent_share"] == pytest.approx(0.25) and row["macro_f1"] == pytest.approx(0.75)


def test_condition_deltas_pair_same_system_and_seed():
    settings = V.load_settings()
    labels = np.array([0, 2, 3, 4] * 10)
    original = np.array([0, 2, 0, 4] * 10)
    matched = labels.copy()
    predictions = {("original", "none", 42): original, ("matched", "none", 42): matched, ("original", "baseline", 43): original}
    table = V.condition_deltas(labels, predictions, CLASSES, [0, 2, 3, 4], V.bootstrap_indices(len(labels), settings))
    assert len(table) == 1 and table.loc[0, "system"] == "none" and table.loc[0, "seed"] == 42
    assert table.loc[0, "matched_f1"] == pytest.approx(1.0) and table.loc[0, "delta"] > 0 and table.loc[0, "low"] <= table.loc[0, "delta"] <= table.loc[0, "high"]


def test_seed_mean_and_direction_table():
    frame = pd.DataFrame({"arm": ["a", "a", "b"], "f1": [0.8, 0.9, 0.7]})
    out = V.seed_mean(frame, "f1", ["arm"]).set_index("arm")
    assert out.loc["a", "f1_mean"] == pytest.approx(0.85) and out.loc["b", "f1_sd"] == 0.0 and out.loc["a", "seeds"] == 2
    table = V.direction_table([{"direction": "x", "in_domain_f1": 0.95, "cross_f1": 0.75}])
    assert table.loc[0, "gap"] == pytest.approx(0.20)


def test_class_tables_match_v1_layout():
    labels = np.array([0, 0, 2, 3, 4, 4])
    predictions = {("m", "none", 42): np.array([0, 1, 2, 3, 4, 3])}
    recall, confusion = V.class_tables(labels, predictions, CLASSES, [0, 2, 3, 4], ("model", "system", "seed"))
    assert recall.set_index("class").loc["ALGAL_LEAF_SPOT", "recall"] == pytest.approx(0.5)
    row = confusion[(confusion["true"] == "PHOMOPSIS_LEAF_SPOT") & (confusion["pred"] == "LEAF_BLIGHT")]
    assert row["share"].item() == pytest.approx(0.5) and set(confusion["model"]) == {"m"}
