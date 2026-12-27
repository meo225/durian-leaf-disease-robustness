"""Inference cho một ảnh lá sầu riêng (task 7.1).

Đi qua đúng các hàm của thực nghiệm: resize của pipeline, `AdaptivePipeline` với bộ chọn đã khóa, và mô hình đóng băng. Vì vậy cùng một ảnh cho cùng
kết quả với phần đánh giá.

    python -m src.inference duong/dan/anh.jpg
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import torch
import yaml
from PIL import Image, ImageOps, UnidentifiedImageError
from torchvision.transforms import functional as TF

from src.corruption.benchmark import corrupt_tensor, load_conditions, load_seed
from src.data.transforms import ConditionalResize
from src.evaluation.reference import load_trained_model
from src.selector.pipeline import AdaptivePipeline, apply_action, freeze

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = "configs/demo.yaml"


class InvalidImage(ValueError):
    """Ảnh không dùng được cho mô hình. Nội dung lỗi hiển thị được cho người dùng."""


@dataclass(frozen=True)
class Prediction:
    """Dự đoán của một nhánh cho một ảnh."""

    branch: str
    label: str
    confidence: float
    probabilities: Mapping[str, float]
    latency_ms: float
    low_confidence: bool


@dataclass(frozen=True)
class Result:
    """Kết quả đầy đủ cho một ảnh. `original` và `processed` là ảnh RGB uint8 H×W×3."""

    action: str
    features: Mapping[str, float]
    predictions: Mapping[str, Prediction]
    original: np.ndarray
    processed: np.ndarray


def _resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def _yaml(path: str | Path) -> dict[str, Any]:
    return yaml.safe_load(_resolve(path).read_text(encoding="utf-8"))


def open_image(path: str | Path) -> Image.Image:
    try:
        with Image.open(path) as image:
            image.load()
            return image.copy()
    except (UnidentifiedImageError, OSError) as error:
        raise InvalidImage("Không đọc được ảnh. Hãy dùng file JPG hoặc PNG.") from error


def to_array(image: torch.Tensor) -> np.ndarray:
    return (image.clamp(0, 1) * 255).round().byte().permute(1, 2, 0).numpy()


class DurianLeafService:
    """Nạp mô hình một lần rồi dự đoán từng ảnh."""

    def __init__(self, config: Mapping[str, Any], reference: torch.nn.Module, retrained: torch.nn.Module | None = None,
                 device: torch.device | str = "cpu") -> None:
        self.config = config
        self.device = torch.device(device)
        self.pipeline_cfg = _yaml(config["pipeline_config"])
        self.classes = list(self.pipeline_cfg["classes"])
        self.selector = AdaptivePipeline.from_files(config["selector"]["config"], config["selector"]["calibrated"], require_locked=True)
        self.reference = freeze(reference).to(self.device)
        self.retrained = None if retrained is None else freeze(retrained).to(self.device)
        self.resize = ConditionalResize(int(self.pipeline_cfg["image_size"]))
        self.conditions = load_conditions(config["corruption_config"], "val")
        self.seed = load_seed(config["corruption_config"])
        self.unseen, self.unseen_seed = self._load_unseen(config.get("unseen_corruption_config"))
        self.mean = torch.tensor(self.pipeline_cfg["mean"], device=self.device).view(1, 3, 1, 1)
        self.std = torch.tensor(self.pipeline_cfg["std"], device=self.device).view(1, 3, 1, 1)
        # Lần chạy đầu của mô hình luôn chậm. Chạy nháp để độ trễ hiển thị không gồm phần khởi động.
        blank = torch.zeros(3, *self.resize.target_size)
        for model in filter(None, (self.reference, self.retrained)):
            self._probabilities(model, blank)

    @staticmethod
    def _load_unseen(path: str | None) -> tuple[dict[str, dict[str, Any]], int]:
        """Các họ mới của bộ v2, chỉ để trình diễn. Máy không cài được `imagecorruptions` thì bỏ qua, phần còn lại vẫn chạy."""
        if not path:
            return {}, 0
        try:
            import imagecorruptions  # noqa: F401
        except ImportError:
            return {}, 0
        return load_conditions(path, "val"), load_seed(path)

    @classmethod
    def from_config(cls, path: str | Path = CONFIG_PATH, device: str | None = None) -> "DurianLeafService":
        config = _yaml(path)
        chosen = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        classes = len(_yaml(config["pipeline_config"])["classes"])

        def load(spec: Mapping[str, Any]) -> torch.nn.Module:
            return load_trained_model(_yaml(spec["train_config"]), folder / spec["checkpoint"], classes, chosen)

        folder = _resolve(config["checkpoint_dir"])
        if not (folder / config["reference"]["checkpoint"]).is_file():
            raise FileNotFoundError(f"Thiếu {config['reference']['checkpoint']} trong {folder}. Cách tải ở mục Demo của README.md.")
        retrained = load(config["retrained"]) if (folder / config["retrained"]["checkpoint"]).is_file() else None
        return cls(config, load(config["reference"]), retrained, chosen)

    def prepare(self, image: Image.Image) -> torch.Tensor:
        """Kiểm tra ảnh, xoay theo EXIF, cắt giữa thành vuông và về kích thước của mô hình, như ảnh ngoài miền ở P6.2. Trả về tensor 3×H×W từ 0 đến 1."""
        image = ImageOps.exif_transpose(image)
        if min(image.size) < int(self.config["min_side"]):
            raise InvalidImage(f"Ảnh quá nhỏ ({image.width}×{image.height}). Cần mỗi cạnh ít nhất {self.config['min_side']} điểm ảnh.")
        if "A" in image.getbands() or "transparency" in image.info:
            rgba = image.convert("RGBA")
            image = Image.alpha_composite(Image.new("RGBA", rgba.size, "white"), rgba)
        image = image.convert("RGB")
        if image.width != image.height:
            side = min(image.size)
            left, top = (image.width - side) // 2, (image.height - side) // 2
            image = image.crop((left, top, left + side, top + side))
        return TF.to_tensor(self.resize(image))

    def degrade(self, image: torch.Tensor, condition: str) -> torch.Tensor:
        """Làm hỏng ảnh theo một điều kiện của benchmark, để trình diễn."""
        if condition in self.conditions:
            spec, seed = self.conditions[condition], self.seed
        elif condition in self.unseen:
            spec, seed = self.unseen[condition], self.unseen_seed
        else:
            raise KeyError(f"Điều kiện không có trong benchmark: {condition}.")
        # Tên điều kiện là một phần của seed, nên truyền đúng tên để ảnh hỏng giống hệt ảnh trong thực nghiệm.
        return corrupt_tensor(image, condition, spec, seed)

    @torch.no_grad()
    def _probabilities(self, model: torch.nn.Module, image: torch.Tensor) -> np.ndarray:
        logits = model((image.unsqueeze(0).to(self.device) - self.mean) / self.std)
        return torch.softmax(logits.float(), dim=1)[0].cpu().numpy()

    def _predict(self, branch: str, model: torch.nn.Module, image: torch.Tensor, extra_ms: float = 0.0) -> Prediction:
        start = time.perf_counter()
        probabilities = self._probabilities(model, image)
        elapsed = (time.perf_counter() - start) * 1000 + extra_ms
        best = int(probabilities.argmax())
        return Prediction(branch, self.classes[best], float(probabilities[best]), dict(zip(self.classes, map(float, probabilities))), elapsed,
                          bool(probabilities[best] < float(self.config["low_confidence"])))

    def analyze(self, image: Image.Image | torch.Tensor) -> Result:
        """Dự đoán của mọi nhánh cho một ảnh. Nhận ảnh PIL, hoặc tensor đã qua `prepare`."""
        tensor = image if isinstance(image, torch.Tensor) else self.prepare(image)
        start = time.perf_counter()
        decision = self.selector.decide(tensor)
        processed = apply_action(tensor, self.selector.actions[decision.action])
        selector_ms = (time.perf_counter() - start) * 1000
        predictions = {"none": self._predict("none", self.reference, tensor), "selector": self._predict("selector", self.reference, processed, selector_ms)}
        if self.retrained is not None:
            predictions["retrained"] = self._predict("retrained", self.retrained, tensor)
        return Result(decision.action, decision.features, predictions, to_array(tensor), to_array(processed))


def main() -> None:
    parser = argparse.ArgumentParser(description="Dự đoán bệnh trên một ảnh lá sầu riêng, in kết quả JSON.")
    parser.add_argument("image")
    parser.add_argument("--config", default=CONFIG_PATH)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        image = open_image(args.image)
        result = DurianLeafService.from_config(args.config).analyze(image)
    except (InvalidImage, FileNotFoundError) as error:
        raise SystemExit(str(error)) from error
    print(json.dumps({"action": result.action, "features": result.features, "predictions": {k: asdict(v) for k, v in result.predictions.items()}},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
