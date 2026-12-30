"""Dữ liệu và bằng chứng cho demo: ảnh chọn được, dự đoán đã lưu ở các lần đánh giá, mã băm checkpoint. Không phụ thuộc Gradio."""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ALL = "all"


@dataclass(frozen=True)
class Sample:
    path: str
    label: str
    key: str  # tên ảnh trong file dự đoán đã lưu


def load_durian(config: Mapping[str, Any]) -> list[Sample]:
    """Ảnh của tập test DurianLDD theo manifest đã khóa. Máy không có dữ liệu thì trả về danh sách rỗng."""
    manifest, folder = ROOT / config["manifest"], ROOT / config["image_root"]
    if not manifest.is_file():
        return []
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["split"] == config["split"]]
    return [Sample(str(folder / row["image_path"]), row["class_name"], row["image_path"]) for row in rows if (folder / row["image_path"]).is_file()]


def load_mendeley(config: Mapping[str, Any]) -> list[Sample]:
    """Đúng 1676 ảnh Mendeley của đánh giá ngoài miền (6.2): 4 lớp chung, đã bỏ ảnh trùng với DurianLDD. Chưa tải bộ này thì trả về rỗng."""
    folder, saved = ROOT / config["image_root"], ROOT / config["predictions"]
    if not folder.is_dir() or not saved.is_file():
        return []
    files = {path.name: path for path in folder.rglob("*") if path.suffix.lower() in (".jpg", ".jpeg", ".png")}
    with np.load(saved, allow_pickle=False) as store:
        keys = [str(key) for key in store["paths"]]
    found = []
    for key in keys:
        parts = Path(key).parts
        if parts[-1] in files:
            found.append(Sample(str(files[parts[-1]]), config["class_map"][parts[-2]], key))
    return found


def draw(samples: Sequence[Sample], label: str, count: int, rng) -> list[Sample]:
    """Bốc ngẫu nhiên. Khi xem mọi lớp thì chia đều số ảnh cho các lớp."""
    if label != ALL:
        pool = [item for item in samples if item.label == label]
        return rng.sample(pool, min(count, len(pool)))
    classes = sorted({item.label for item in samples})
    return [item for name in classes for item in draw(samples, name, count // len(classes), rng)]


class Saved:
    """Dự đoán từng ảnh đã lưu ở đánh giá cuối trên test (6.1) và đánh giá ngoài miền (6.2)."""

    def __init__(self, test_files: Sequence[Path], external_file: Path | None = None) -> None:
        self.conditions: dict[str, dict[str, np.ndarray]] = {}
        self.index: dict[str, int] = {}
        self.labels = np.array([])
        for path in filter(Path.is_file, test_files):
            with np.load(path, allow_pickle=False) as store:
                meta = json.loads(str(store["meta_json"]))
                self.index = {name: k for k, name in enumerate(meta["paths"])}
                self.labels = store["labels"]
                tables = {system: store[f"pred_{k}"] for k, system in enumerate(meta["predictions"])}
                for row, condition in enumerate(store["conditions"]):
                    self.conditions[str(condition)] = {system: table[row] for system, table in tables.items()}
        self.external: dict[str, np.ndarray] = {}
        self.external_index: dict[str, int] = {}
        self.external_labels = np.array([])
        if external_file and external_file.is_file():
            with np.load(external_file, allow_pickle=False) as store:
                self.external_index = {str(name): k for k, name in enumerate(store["paths"])}
                self.external_labels = store["labels"]
                self.external = {name: store[name] for name in store.files if name.startswith("external__")}

    def accuracy(self, source: str, condition: str, method: Mapping[str, str]) -> tuple[int, int] | None:
        """(số ảnh đoán đúng, tổng số ảnh) của một phương pháp trên cả bộ ở một tình trạng ảnh. Không có số đã lưu thì trả về None."""
        if source == "durian":
            predicted, labels = self.conditions.get(condition, {}).get(method["saved"]), self.labels
        elif source == "mendeley" and condition == "clean":
            predicted, labels = self.external.get(method["external"]), self.external_labels
        else:
            return None
        return None if predicted is None else (int((predicted == labels).sum()), len(labels))

    def prediction(self, source: str, condition: str, method: Mapping[str, str], key: str) -> int | None:
        """Lớp mà lần đánh giá đã đoán cho đúng ảnh này, để đối chiếu với lần chạy trực tiếp."""
        if source == "durian":
            table, index = self.conditions.get(condition, {}).get(method["saved"]), self.index
        elif source == "mendeley" and condition == "clean":
            table, index = self.external.get(method["external"]), self.external_index
        else:
            return None
        return None if table is None or key not in index else int(table[index[key]])


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def recorded_sha256(test_files: Sequence[Path], checkpoint: str) -> str | None:
    """Mã băm của checkpoint đã dùng ở đánh giá cuối."""
    for path in filter(Path.is_file, test_files):
        with np.load(path, allow_pickle=False) as store:
            return json.loads(str(store["meta_json"]))["checkpoint_sha256"].get(checkpoint)
    return None
