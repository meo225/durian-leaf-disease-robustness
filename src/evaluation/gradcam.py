"""Grad-CAM và Grad-CAM++ cho phân tích lỗi (task 6.3). Notebook 21 lo phần chạy.

Cài trực tiếp bằng hook của PyTorch, không thêm thư viện. Swin-Tiny của timm trả đặc trưng các tầng dạng NHWC (B × H × W × C),
CNN trả NCHW. `GradCAM` nhận cả hai, mặc định đoán theo hình dạng: chiều cuối lớn hơn chiều thứ hai thì coi là NHWC.

Đặc tả ở `docs/task-6.3-gradcam.md`. Chỉ đọc ảnh test và dự đoán đã lưu ở 6.1 để chọn ca, không ra quyết định nào cho model hay bộ chọn.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as functional
import yaml
from torch import nn

from src.corruption.benchmark import ROOT

METHODS = ("gradcam", "gradcam++")
LAYOUTS = ("auto", "nchw", "nhwc")
SETTINGS_PATH = "configs/gradcam.yaml"


def load_settings(path: str | Path = SETTINGS_PATH) -> dict[str, Any]:
    """Đọc `configs/gradcam.yaml` và kiểm giá trị."""
    path = Path(path)
    settings = yaml.safe_load((path if path.is_absolute() else ROOT / path).read_text(encoding="utf-8"))
    if settings.get("task") != "6.3":
        raise ValueError("gradcam.yaml phải có task: '6.3'.")
    if not settings["cam"]["methods"] or not set(settings["cam"]["methods"]) <= set(METHODS) or settings["cam"]["methods"][0] != "gradcam":
        raise ValueError(f"cam.methods phải bắt đầu bằng gradcam và chỉ gồm {METHODS}.")
    if not 0 < float(settings["cam"]["top_fraction"]) <= 1 or not 0 <= float(settings["cam"]["center_margin"]) < 0.5:
        raise ValueError("cam.top_fraction hoặc cam.center_margin không hợp lệ.")
    if int(settings["cases"]["per_kind"]) < 1 or settings["cam"]["target"] not in ("label", "prediction"):
        raise ValueError("cases.per_kind phải ≥ 1 và cam.target là label hoặc prediction.")
    return settings


def swin_target_layer(model: nn.Module) -> nn.Module:
    """Tầng cuối của Swin-Tiny trong timm (`layers[-1]`, đầu ra 7 × 7 × 768 với ảnh 224). Báo lỗi nếu model không có cấu trúc này."""
    layers = getattr(model, "layers", None)
    if layers is None or len(layers) == 0:
        raise ValueError("Model không có thuộc tính `layers` như Swin của timm. Truyền tầng đích bằng tay.")
    return layers[-1]


def to_nchw(tensor: torch.Tensor, layout: str = "auto") -> torch.Tensor:
    """Đưa đặc trưng 4 chiều về NCHW. Đặc trưng dạng token B × L × C (L là số chính phương) được xếp lại thành lưới vuông."""
    if layout not in LAYOUTS:
        raise ValueError(f"layout phải là một trong {LAYOUTS}.")
    if tensor.ndim == 3:
        side = int(round(tensor.shape[1] ** 0.5))
        if side * side != tensor.shape[1]:
            raise ValueError(f"Không xếp được {tensor.shape[1]} token thành lưới vuông.")
        return tensor.reshape(tensor.shape[0], side, side, tensor.shape[2]).permute(0, 3, 1, 2)
    if tensor.ndim != 4:
        raise ValueError(f"Cần đặc trưng 3 hoặc 4 chiều, nhận {tuple(tensor.shape)}.")
    if layout == "nhwc" or (layout == "auto" and tensor.shape[-1] > tensor.shape[1]):
        return tensor.permute(0, 3, 1, 2)
    return tensor


class GradCAM:
    """Grad-CAM (Selvaraju và cộng sự 2017) và Grad-CAM++ (Chattopadhay và cộng sự 2018) trên một tầng đích.

    Gọi `cam(images, targets)` với ảnh đã chuẩn hóa (B × 3 × H × W) và lớp đích (B,). Trả về bản đồ B × H × W trong [0, 1] cùng logit.
    Bản đồ phẳng (toàn 0) giữ nguyên 0, không chia cho 0.
    """

    def __init__(self, model: nn.Module, layer: nn.Module, method: str = "gradcam", layout: str = "auto") -> None:
        if method not in METHODS:
            raise ValueError(f"method phải là một trong {METHODS}.")
        self.model, self.method, self.layout = model.eval(), method, layout
        self._activation: torch.Tensor | None = None
        self._handle = layer.register_forward_hook(self._keep)

    def _keep(self, module: nn.Module, inputs: Any, output: torch.Tensor) -> None:
        output.retain_grad()
        self._activation = output

    def close(self) -> None:
        self._handle.remove()

    def __enter__(self) -> "GradCAM":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def __call__(self, images: torch.Tensor, targets: Sequence[int] | torch.Tensor) -> tuple[np.ndarray, np.ndarray]:
        targets = torch.as_tensor(targets, device=images.device, dtype=torch.long)
        if targets.shape != (images.shape[0],):
            raise ValueError("Cần đúng một lớp đích cho mỗi ảnh.")
        self.model.zero_grad(set_to_none=True)
        with torch.enable_grad():
            # Ảnh vào cần gradient để tầng đích có gradient cả khi trọng số model đã bị đóng băng (requires_grad False).
            logits = self.model(images.detach().clone().requires_grad_(True))
            logits.gather(1, targets[:, None]).sum().backward()
        if self._activation is None or self._activation.grad is None:
            raise RuntimeError("Tầng đích không nhận được gradient. Kiểm tra tầng có nằm trên đường tới logit không.")
        activation = to_nchw(self._activation.detach(), self.layout)
        gradient = to_nchw(self._activation.grad.detach(), self.layout)
        if self.method == "gradcam":
            weights = gradient.mean(dim=(2, 3), keepdim=True)
        else:
            squared, cubed = gradient.pow(2), gradient.pow(3)
            denominator = 2 * squared + activation.sum(dim=(2, 3), keepdim=True) * cubed
            alpha = squared / torch.where(denominator != 0, denominator, torch.ones_like(denominator))
            weights = (alpha * functional.relu(gradient)).sum(dim=(2, 3), keepdim=True)
        cam = functional.relu((weights * activation).sum(dim=1, keepdim=True))
        cam = functional.interpolate(cam, size=images.shape[-2:], mode="bilinear", align_corners=False).squeeze(1)
        low = cam.flatten(1).min(dim=1).values.view(-1, 1, 1)
        high = cam.flatten(1).max(dim=1).values.view(-1, 1, 1)
        span = high - low
        cam = torch.where(span > 0, (cam - low) / torch.where(span > 0, span, torch.ones_like(span)), torch.zeros_like(cam))
        self._activation = None
        return cam.cpu().numpy(), logits.detach().cpu().numpy()


# --- So sánh bản đồ ---------------------------------------------------------------------------------------------------------------------


def top_region(cam: np.ndarray, fraction: float = 0.2) -> np.ndarray:
    """Mặt nạ của `fraction` điểm ảnh có giá trị cao nhất."""
    if not 0 < fraction <= 1:
        raise ValueError("fraction phải nằm trong (0, 1].")
    flat = np.asarray(cam, dtype=float).ravel()
    keep = max(1, int(round(fraction * flat.size)))
    mask = np.zeros(flat.size, dtype=bool)
    mask[np.argsort(-flat, kind="stable")[:keep]] = True
    return mask.reshape(np.shape(cam))


def top_iou(a: np.ndarray, b: np.ndarray, fraction: float = 0.2) -> float:
    """IoU giữa vùng nổi bật nhất của hai bản đồ: 1 là chú ý cùng chỗ, gần 0 là chú ý chỗ khác."""
    left, right = top_region(a, fraction), top_region(b, fraction)
    union = np.logical_or(left, right).sum()
    return float(np.logical_and(left, right).sum() / union) if union else 1.0


def cam_correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Tương quan Pearson giữa hai bản đồ. NaN nếu một bản đồ phẳng."""
    left, right = np.asarray(a, dtype=float).ravel(), np.asarray(b, dtype=float).ravel()
    if left.std() == 0 or right.std() == 0:
        return float("nan")
    return float(np.corrcoef(left, right)[0, 1])


def center_energy(cam: np.ndarray, margin: float = 0.15) -> float:
    """Phần năng lượng bản đồ rơi vào vùng giữa ảnh (bỏ `margin` mỗi cạnh). Thấp nghĩa là model nhìn ra mép, nơi thường là nền."""
    cam = np.asarray(cam, dtype=float)
    total = cam.sum()
    if total == 0:
        return float("nan")
    height, width = cam.shape
    top, left = int(round(margin * height)), int(round(margin * width))
    return float(cam[top : height - top, left : width - left].sum() / total)


# --- Chọn ca từ dự đoán của 6.1 ---------------------------------------------------------------------------------------------------------

CASE_KINDS = ("selector_fixes", "selector_breaks", "small_class_miss", "retrained_fixes")


def select_cases(labels: np.ndarray, names: Sequence[str], predictions: Mapping[str, np.ndarray], small_class: int, per_kind: int,
                 seed: int = 0, severity: int | None = 3) -> pd.DataFrame:
    """Chọn ca đại diện từ ma trận dự đoán (1 + C) × N của 6.1.

    `predictions` cần khóa `none`, `selector` (reference) và `retrained` (nhánh suy giảm seed 42). Bốn loại ca:
    bộ chọn sửa đúng (không xử lý sai, bộ chọn đúng), bộ chọn làm hỏng (ngược lại), lớp nhỏ bị đoán sai khi không xử lý,
    huấn luyện lại sửa đúng mà bộ chọn không sửa. `severity` giới hạn ở một mức (None là mọi mức). Lấy mẫu ngẫu nhiên có seed, mỗi họ tối đa
    một ca mỗi loại trước, rồi mới lấy thêm, để ca trải đều các họ.
    """
    names = list(names)
    rows = []
    rng = np.random.default_rng(seed)
    none, selector, retrained = (np.asarray(predictions[key]) for key in ("none", "selector", "retrained"))
    for position, name in enumerate(names, start=1):
        family, level = name.rsplit("_s", 1)
        if severity is not None and int(level) != severity:
            continue
        right_none, right_selector, right_retrained = none[position] == labels, selector[position] == labels, retrained[position] == labels
        masks = {
            "selector_fixes": ~right_none & right_selector,
            "selector_breaks": right_none & ~right_selector,
            "small_class_miss": (labels == small_class) & ~right_none,
            "retrained_fixes": ~right_none & ~right_selector & right_retrained,
        }
        for kind, mask in masks.items():
            for image in np.flatnonzero(mask):
                rows.append({"kind": kind, "condition": name, "family": family, "severity": int(level), "image": int(image), "label": int(labels[image]),
                             "pred_none": int(none[position, image]), "pred_selector": int(selector[position, image]), "pred_retrained": int(retrained[position, image]),
                             "order": float(rng.random())})
    frame = pd.DataFrame(rows, columns=["kind", "condition", "family", "severity", "image", "label", "pred_none", "pred_selector", "pred_retrained", "order"])
    if frame.empty:
        return frame.drop(columns="order")
    frame = frame.sort_values(["kind", "order"]).assign(rank=lambda f: f.groupby(["kind", "family"]).cumcount())
    picked = frame.sort_values(["kind", "rank", "order"]).groupby("kind", sort=False).head(per_kind)
    return picked.drop(columns=["order", "rank"]).reset_index(drop=True)
