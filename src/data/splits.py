"""Quản lý và tải các tập dữ liệu phân chia (train, val, test) của DurianLDD."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pandas as pd

_ROOT_DIR = Path(__file__).resolve().parent.parent.parent
MANIFEST_PATH = _ROOT_DIR / "manifests" / "split_manifest.csv"
META_PATH = _ROOT_DIR / "manifests" / "split_meta.json"
VALID_SPLITS = {"train", "val", "test"}
# Đặt biến này thành một thư mục chứa split_manifest.csv và split_meta.json để đọc split của bộ dữ liệu khác (task 6.2b).
# Không đặt thì dùng split DurianLDD đã khóa. Cổng FINAL_EVAL và kiểm sha256 áp dụng như nhau cho mọi manifest.
MANIFEST_DIR_ENV = "SPLIT_MANIFEST_DIR"


def manifest_paths() -> tuple[Path, Path]:
    """Đường dẫn manifest và meta đang dùng: thư mục trong SPLIT_MANIFEST_DIR nếu có, ngược lại là split DurianLDD."""
    override = os.environ.get(MANIFEST_DIR_ENV, "").strip()
    if not override:
        return MANIFEST_PATH, META_PATH
    folder = Path(override)
    folder = folder if folder.is_absolute() else _ROOT_DIR / folder
    return folder / "split_manifest.csv", folder / "split_meta.json"


def _compute_sha256(path: Path) -> str:
    """SHA256 của nội dung file, quy xuống dòng về LF.

    Windows giữ CRLF và Linux giữ LF. Hai dạng này là cùng một manifest.
    """
    payload = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(payload).hexdigest()


def get_split(name: str) -> pd.DataFrame:
    """Đọc dữ liệu của một tập phân chia từ manifest đã khóa.

    Args:
        name: Tên tập phân chia ('train', 'val', hoặc 'test').

    Returns:
        DataFrame chứa các ảnh thuộc tập tương ứng.

    Raises:
        ValueError: Nếu tên tập không hợp lệ hoặc mã SHA256 không khớp.
        PermissionError: Nếu truy cập tập 'test' khi chưa đặt FINAL_EVAL=1.
        FileNotFoundError: Nếu tệp manifest hoặc meta không tồn tại.
    """
    normalized_name = name.strip().lower()
    if normalized_name not in VALID_SPLITS:
        raise ValueError(
            f"Tên tập không hợp lệ: '{name}'. Phải là một trong {sorted(VALID_SPLITS)}."
        )

    if normalized_name == "test" and os.environ.get("FINAL_EVAL") != "1":
        raise PermissionError(
            "Tập test đã bị khóa! Không được phép truy cập tập test trừ khi biến môi trường FINAL_EVAL=1."
        )

    manifest_path, meta_path = manifest_paths()
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp manifest tại: {manifest_path}")
    if not meta_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp siêu dữ liệu tại: {meta_path}")

    with meta_path.open("r", encoding="utf-8") as handle:
        meta_info = json.load(handle)

    expected_sha256 = meta_info.get("manifest_sha256")
    actual_sha256 = _compute_sha256(manifest_path)
    if actual_sha256 != expected_sha256:
        raise ValueError(
            f"Tính toàn vẹn của manifest bị vi phạm! Mã băm SHA256 thực tế ({actual_sha256}) "
            f"không khớp với mã băm lưu trong meta ({expected_sha256})."
        )

    df_manifest = pd.read_csv(manifest_path)
    subset = df_manifest[df_manifest["split"] == normalized_name].copy().reset_index(drop=True)
    return subset
