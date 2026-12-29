"""Kiểm tra phần dựng manifest gộp của task 6.2 v3 (không cần ảnh, không cần GPU)."""

import json
import os

import pandas as pd
import pytest

from src.data import splits
from src.evaluation import external_domain_v2 as V
from src.evaluation import joint_training as J

CLASS_MAP = {"Leaf_Algal": "ALGAL_LEAF_SPOT", "Leaf_Blight": "LEAF_BLIGHT", "Leaf_Healthy": "HEALTHY_LEAF",
             "Leaf_Phomopsis": "PHOMOPSIS_LEAF_SPOT", "Leaf_Colletotrichum": None, "Leaf_Rhizoctonia": None}


def _durian():
    return pd.DataFrame({"image_path": ["a/1.jpg", "a/2.jpg", "b/3.jpg"], "class_name": ["LEAF_BLIGHT"] * 3,
                         "group_id": [0, 1, 2], "split": ["train", "val", "test"]})


def _mendeley():
    return pd.DataFrame({"image_path": ["train/x.jpg", "val/y.jpg", "test/z.jpg"], "class_name": ["Leaf_Blight", "Leaf_Healthy", "Leaf_Algal"],
                         "group_id": [0, 1, 2], "split": ["train", "val", "test"]})


def test_joint_frame_prefixes_relabels_and_drops_mendeley_test():
    frame = J.joint_frame(_durian(), _mendeley(), CLASS_MAP, 1000, ["train", "val"])
    assert len(frame) == 5
    assert not frame["image_path"].str.contains("test/z.jpg").any(), "ảnh test Mendeley không được vào manifest"
    mendeley = frame[frame["image_path"].str.startswith("mendeley/")]
    assert set(mendeley["class_name"]) == {"LEAF_BLIGHT", "HEALTHY_LEAF"}
    assert mendeley["group_id"].min() >= 1000, "group_id Mendeley phải cách hẳn group_id DurianLDD"
    assert set(frame[frame["image_path"].str.startswith("durian/")]["split"]) == {"train", "val", "test"}


def test_joint_frame_rejects_unmapped_class():
    bad = _mendeley()
    bad.loc[0, "class_name"] = "Leaf_Colletotrichum"
    with pytest.raises(ValueError, match="không có đích"):
        J.joint_frame(_durian(), bad, CLASS_MAP, 1000, ["train", "val"])


def test_settings_forbid_mendeley_test(tmp_path):
    path = tmp_path / "joint.yaml"
    text = (J.ROOT / "configs/joint_durian.yaml").read_text(encoding="utf-8").replace("[train, val]", "[train, val, test]")
    path.write_text(text.replace("base_config: configs/external_durian_v2.yaml", f"base_config: {J.ROOT / 'configs/external_durian_v2.yaml'}"), encoding="utf-8")
    with pytest.raises(ValueError, match="Test không mở"):
        J.load_settings(path)


def test_real_manifests_give_expected_counts(tmp_path, monkeypatch):
    settings = J.load_settings()
    durian = pd.read_csv(J.ROOT / "manifests/split_manifest.csv")
    mendeley = pd.read_csv(J.ROOT / settings["base"]["reverse"]["manifest_dir"] / "split_manifest.csv")
    settings["joint"]["manifest_dir"] = str(tmp_path / "joint")
    manifest, meta = J.write_joint_manifest(settings, durian, mendeley, commit="test")
    info = json.loads(meta.read_text(encoding="utf-8"))
    assert info["split_counts"]["train"] == 3105 + 1178
    assert info["split_counts"]["val"] == 444 + 167
    classes = list(settings["base"]["base"]["external"]["class_map"].values())
    override = J.joint_pipeline_override(settings, [c for c in dict.fromkeys(classes) if c])
    assert override["expected_train_count"] == 4283 and override["expected_val_count"] == 611
    monkeypatch.setenv(splits.MANIFEST_DIR_ENV, str(tmp_path / "joint"))
    assert len(splits.get_split("train")) == 4283, "get_split phải đọc được manifest gộp và qua kiểm sha256"
    assert len(splits.get_split("val")) == 611


def test_durian_paths_resolve_under_durian_ldd_root():
    """Đường dẫn DurianLDD trong manifest đã có `DLD_FinalDataset_224_spit/`, nên `durian` phải trỏ tới thư mục chứa nó, không phải vào trong nó."""
    durian = pd.read_csv(J.ROOT / "manifests/split_manifest.csv")
    frame = J.joint_frame(durian, _mendeley(), CLASS_MAP, 1000, ["train", "val"])
    first = frame[frame["image_path"].str.startswith("durian/")]["image_path"].iloc[0]
    assert first.split("/")[1] == "DLD_FinalDataset_224_spit", first
