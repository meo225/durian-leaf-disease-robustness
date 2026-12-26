"""Test inference của demo (task 7.1): kiểm tra đầu vào, và cùng kết quả với pipeline đã dùng để đánh giá."""

import numpy as np
import pytest
import torch
import yaml
from PIL import Image

from src.inference import CONFIG_PATH, DurianLeafService, InvalidImage, _resolve, open_image
from src.selector.pipeline import AdaptivePipeline


class TinyModel(torch.nn.Module):
    def __init__(self, scale: float = 1.0) -> None:
        super().__init__()
        self.head = torch.nn.Linear(3, 5, bias=False)
        torch.nn.init.normal_(self.head.weight, std=scale, generator=torch.Generator().manual_seed(0))

    def forward(self, images):
        return self.head(images.std(dim=(2, 3)))


@pytest.fixture(scope="module")
def service():
    config = yaml.safe_load(_resolve(CONFIG_PATH).read_text(encoding="utf-8"))
    return DurianLeafService(config, TinyModel())


def leaf(size=(224, 224), seed=0):
    noise = np.random.default_rng(seed).integers(0, 255, (size[1] // 8 + 1, size[0] // 8 + 1, 3), dtype=np.uint8)
    return Image.fromarray(noise).resize(size)


def test_matches_evaluation_pipeline(service):
    """Cùng ảnh thì demo và `AdaptivePipeline.predict_proba` phải ra cùng hành động và xác suất, trên ảnh sạch và ảnh hỏng."""
    evaluation = AdaptivePipeline.from_files(reference=TinyModel(), pipeline_cfg=service.pipeline_cfg, require_locked=True)
    actions = set()
    for condition in (None, "blur_s3", "noise_s3"):
        tensor = service.prepare(leaf())
        if condition is not None:
            tensor = service.degrade(tensor, condition)
        result = service.analyze(tensor)
        expected, decisions = evaluation.predict_proba((tensor * 255).round().to(torch.uint8).unsqueeze(0))
        assert result.action == decisions[0].action
        assert list(result.predictions["selector"].probabilities.values()) == pytest.approx(expected[0].tolist(), abs=1e-5)
        actions.add(result.action)
    assert len(actions) > 1, "ảnh thử phải làm bộ chọn đổi hành động ít nhất một lần"


def test_retrained_branch_is_optional_and_skips_selector(service):
    assert set(service.analyze(leaf()).predictions) == {"none", "selector"}
    both = DurianLeafService(service.config, TinyModel(), TinyModel(3.0))
    tensor = both.degrade(both.prepare(leaf()), "noise_s3")
    result = both.analyze(tensor)
    direct = both._probabilities(both.retrained, tensor)
    assert list(result.predictions["retrained"].probabilities.values()) == pytest.approx(direct.tolist())


@pytest.mark.parametrize("image", [leaf((640, 480)), leaf((300, 900)), leaf().convert("L"), leaf().convert("RGBA"), leaf().convert("P")])
def test_prepare_accepts_common_formats(service, image):
    tensor = service.prepare(image)
    assert tuple(tensor.shape) == (3, 224, 224) and 0 <= tensor.min() and tensor.max() <= 1


def test_prepare_rejects_small_image(service):
    with pytest.raises(InvalidImage, match="quá nhỏ"):
        service.prepare(leaf((40, 200)))


def test_open_image_rejects_non_image(tmp_path):
    path = tmp_path / "anh.jpg"
    path.write_text("không phải ảnh", encoding="utf-8")
    with pytest.raises(InvalidImage):
        open_image(path)


def test_low_confidence_flag(service):
    prediction = service.analyze(leaf()).predictions["none"]
    assert prediction.low_confidence == (prediction.confidence < service.config["low_confidence"])


def test_missing_checkpoint_message(tmp_path):
    config = yaml.safe_load(_resolve(CONFIG_PATH).read_text(encoding="utf-8"))
    path = tmp_path / "demo.yaml"
    path.write_text(yaml.safe_dump({**config, "checkpoint_dir": str(tmp_path)}), encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="swin_tiny_seed42.pt"):
        DurianLeafService.from_config(path)
