"""Task 6.2 v3: huấn luyện gộp DurianLDD và Mendeley, đo trên validation của cả hai bộ.

Mô hình có 5 lớp của DurianLDD. Ảnh Mendeley (4 lớp chung, đã đưa về cùng điều kiện lưu ảnh với DurianLDD) được gán nhãn DurianLDD theo
`class_map` của v1 và nhập vào train, val. Hai bộ nằm dưới một thư mục ảnh chung, đường dẫn trong manifest có tiền tố `durian/`, `mendeley/`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd
import yaml

from src.evaluation import external_domain_v2 as V
from src.evaluation import replication as P

ROOT = Path(__file__).resolve().parent.parent.parent
SETTINGS_PATH = ROOT / "configs" / "joint_durian.yaml"
DURIAN_PREFIX, MENDELEY_PREFIX = "durian", "mendeley"


def load_settings(path: str | Path = SETTINGS_PATH, classes: Sequence[str] | None = None) -> dict[str, Any]:
    """Đọc config v3 và config v2 (khóa `base`). Từ chối cấu hình lệch quy tắc đã khóa."""
    path = Path(path)
    settings = yaml.safe_load(path.read_text(encoding="utf-8"))
    settings["base"] = V.load_settings(ROOT / settings["base_config"], classes=classes)
    joint = settings["joint"]
    if joint["arm"] != settings["base"]["reverse"]["arm"]:
        raise ValueError("Nhánh huấn luyện của v3 phải giống nhánh baseline của chiều ngược ở v2.")
    if not joint["seeds"] or len(set(joint["seeds"])) != len(joint["seeds"]):
        raise ValueError("`joint.seeds` phải không rỗng và không trùng.")
    if set(joint["mendeley_splits"]) - {"train", "val"}:
        raise ValueError("Chỉ được đưa split train và val của Mendeley vào huấn luyện gộp. Test không mở.")
    return settings


def joint_frame(durian: pd.DataFrame, mendeley: pd.DataFrame, class_map: Mapping[str, str | None], group_offset: int,
                mendeley_splits: Sequence[str]) -> pd.DataFrame:
    """Manifest gộp: các dòng DurianLDD (mọi split) và các dòng Mendeley thuộc `mendeley_splits`, nhãn Mendeley đổi sang tên lớp DurianLDD.

    Dòng Mendeley của split không được chọn (test) bị bỏ hẳn, nên manifest không chứa ảnh test Mendeley. Manifest vẫn có split test của DurianLDD
    vì `write_manifest` đòi đủ ba split. Tập test đó vẫn bị khóa bởi cổng FINAL_EVAL.
    """
    durian = durian.copy()
    durian["image_path"] = f"{DURIAN_PREFIX}/" + durian["image_path"].astype(str)
    mendeley = mendeley[mendeley["split"].isin(list(mendeley_splits))].copy()
    unmapped = sorted(set(mendeley["class_name"]) - {name for name, target in class_map.items() if target is not None})
    if unmapped:
        raise ValueError(f"Lớp Mendeley không có đích DurianLDD: {unmapped}.")
    mendeley["class_name"] = mendeley["class_name"].map(class_map)
    mendeley["group_id"] = mendeley["group_id"].astype(int) + int(group_offset)
    mendeley["image_path"] = f"{MENDELEY_PREFIX}/" + mendeley["image_path"].astype(str)
    columns = ["image_path", "class_name", "group_id", "split"]
    frame = pd.concat([durian[columns], mendeley[columns]], ignore_index=True)
    if frame["image_path"].duplicated().any():
        raise ValueError("Có đường dẫn ảnh trùng trong manifest gộp.")
    return frame.sort_values(["split", "image_path"]).reset_index(drop=True)


def write_joint_manifest(settings: Mapping[str, Any], durian: pd.DataFrame, mendeley: pd.DataFrame, commit: str = "") -> tuple[Path, Path]:
    """Ghi manifest gộp (cùng dạng manifest DurianLDD, kèm sha256) vào `joint.manifest_dir`."""
    joint = settings["joint"]
    frame = joint_frame(durian, mendeley, settings["base"]["base"]["external"]["class_map"], joint["group_offset"], joint["mendeley_splits"])
    meta = {"task": "6.2-v3", "dataset": settings["base"]["base"]["external"]["doi"],
            "method": "Gộp split DurianLDD và split train, val của Mendeley (6.2b, đã loại ảnh trùng), nhãn Mendeley đổi sang lớp DurianLDD.",
            "classes": list(settings["base"]["base"]["external"]["class_map"].values()), "commit": commit}
    return P.write_manifest(frame, joint["manifest_dir"], meta)


def joint_pipeline_override(settings: Mapping[str, Any], classes: Sequence[str]) -> dict[str, Any]:
    """Phần của configs/pipeline.yaml phải đổi để train gộp: thư mục ảnh chung, số ảnh train, val theo manifest. Hệ lớp vẫn là 5 lớp DurianLDD."""
    import json

    folder = V._resolve(settings["joint"]["manifest_dir"])
    meta = json.loads((folder / "split_meta.json").read_text(encoding="utf-8"))
    root = str(settings["joint"]["image_root"])
    return {"image_root": root, "dataset_root": root, "classes": list(classes), "num_classes": len(classes),
            "expected_train_count": int(meta["split_counts"]["train"]), "expected_val_count": int(meta["split_counts"]["val"])}
