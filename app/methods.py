"""Các phương pháp của đề tài, chạy trên một ảnh qua đúng mô hình và bộ chọn đã khóa."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np
import torch

from src.evaluation.reference import load_trained_model
from src.inference import DurianLeafService, _resolve, _yaml, to_array
from src.selector.pipeline import apply_action, freeze

# `model`: mô hình dùng. `action`: None là đưa thẳng ảnh vào, "selector" là bộ chọn quyết định, còn lại là luôn áp một kỹ thuật.
# `saved`, `external`: tên của phương pháp trong file dự đoán đã lưu ở P6.1 và P6.2.
METHODS = {
    "none": {"name": "Không xử lý", "model": "reference", "action": None, "group": "main",
             "how": "Đưa thẳng ảnh vào mô hình tham chiếu Swin-Tiny. Mốc để so sánh.",
             "saved": "reference/none/42", "external": "external__reference_v1__none__seed42"},
    "selector": {"name": "Bộ chọn xử lý ảnh", "model": "reference", "action": "selector", "group": "main",
                 "how": "Đo chất lượng ảnh, theo luật để giữ nguyên, khử nhiễu hoặc làm nét, rồi đưa vào mô hình tham chiếu.",
                 "saved": "reference/selector/42", "external": "external__reference_v1__selector__seed42"},
    "degradation": {"name": "Huấn luyện lại, ảnh suy giảm", "model": "degradation", "action": None, "group": "main",
                    "how": "Swin-Tiny huấn luyện lại, lúc train đã thấy ảnh bị làm hỏng theo 14 kiểu của benchmark.",
                    "saved": "retrained/degradation/42", "external": "external__retrained__degradation__seed42"},
    "trivialaugment": {"name": "Huấn luyện lại, TrivialAugment", "model": "trivialaugment", "action": None, "group": "main",
                       "how": "Swin-Tiny huấn luyện lại với augmentation tổng quát TrivialAugment, không nhắm vào kiểu hỏng nào.",
                       "saved": "retrained/trivialaugment/42", "external": "external__retrained__trivialaugment__seed42"},
}
for _action, _name in (("unsharp_strong", "Luôn làm nét mạnh"), ("unsharp_mild", "Luôn làm nét nhẹ"),
                       ("bilateral_wide", "Luôn khử nhiễu mạnh"), ("bilateral_narrow", "Luôn khử nhiễu nhẹ")):
    METHODS[_action] = {"name": _name, "model": "reference", "action": _action, "group": "fixed",
                        "how": "Đối chứng: ảnh nào cũng áp cùng một kỹ thuật, rồi đưa vào mô hình tham chiếu.",
                        "saved": f"reference/action:{_action}/42", "external": f"external__reference_v1__action-{_action}__seed42"}

MODEL_KEYS = {"reference": "reference", "degradation": "retrained", "trivialaugment": "trivialaugment"}


@dataclass(frozen=True)
class Run:
    """Kết quả một phương pháp trên một ảnh. `image` là ảnh thật sự đi vào mô hình."""

    method: str
    label: str
    index: int
    probabilities: Mapping[str, float]
    image: np.ndarray
    action: str | None
    preprocess_ms: float
    model_ms: float
    features: Mapping[str, float] = field(default_factory=dict)


class Runner:
    def __init__(self, service: DurianLeafService) -> None:
        self.service = service
        self.models = {"reference": service.reference}
        if service.retrained is not None:
            self.models["degradation"] = service.retrained
        spec = service.config.get("trivialaugment")
        if spec:
            path = _resolve(service.config["checkpoint_dir"]) / spec["checkpoint"]
            if path.is_file():
                model = load_trained_model(_yaml(spec["train_config"]), path, len(service.classes), service.device)
                self.models["trivialaugment"] = freeze(model)

    def available(self) -> list[str]:
        return [key for key, method in METHODS.items() if method["model"] in self.models]

    def run(self, image: torch.Tensor, methods: Sequence[str]) -> list[Run]:
        results = []
        for key in methods:
            method = METHODS[key]
            start = time.perf_counter()
            action, features = method["action"], {}
            if action == "selector":
                decision = self.service.selector.decide(image)
                action, features = decision.action, decision.features
            processed = image if action is None else apply_action(image, self.service.selector.actions[action])
            preprocess_ms = (time.perf_counter() - start) * 1000
            start = time.perf_counter()
            probabilities = self.service._probabilities(self.models[method["model"]], processed)
            model_ms = (time.perf_counter() - start) * 1000
            best = int(probabilities.argmax())
            results.append(Run(key, self.service.classes[best], best, dict(zip(self.service.classes, map(float, probabilities))),
                               to_array(processed), action, preprocess_ms, model_ms, features))
        return results
