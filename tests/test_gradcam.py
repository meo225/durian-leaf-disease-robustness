import numpy as np
import pytest
import torch
import yaml
from torch import nn

from src.evaluation import gradcam as G


class TinyCNN(nn.Module):
    """Kênh 0 của tầng conv chỉ nhìn góc trên trái, đủ để kiểm CAM chỉ đúng vùng đó."""

    def __init__(self, nhwc=False):
        super().__init__()
        self.features = nn.Conv2d(3, 2, kernel_size=1, bias=False)
        with torch.no_grad():
            self.features.weight.copy_(torch.tensor([[[[1.0]], [[0.0]], [[0.0]]], [[[0.0]], [[1.0]], [[0.0]]]]))
        self.nhwc = nhwc
        self.layers = nn.ModuleList([Permute() if nhwc else nn.Identity()])
        self.head = nn.Linear(2, 2, bias=False)
        with torch.no_grad():
            self.head.weight.copy_(torch.eye(2))

    def forward(self, x):
        x = self.layers[0](self.features(x))
        pooled = x.mean(dim=(1, 2)) if self.nhwc else x.mean(dim=(2, 3))
        return self.head(pooled)


class Permute(nn.Module):
    def forward(self, x):
        return x.permute(0, 2, 3, 1)


def _image():
    image = torch.zeros(1, 3, 16, 16)
    image[:, 0, :6, :6] = 1.0  # kênh 0 sáng ở góc trên trái
    image[:, 1, 10:, 10:] = 1.0  # kênh 1 sáng ở góc dưới phải
    return image


@pytest.mark.parametrize("nhwc", [False, True])
@pytest.mark.parametrize("method", G.METHODS)
def test_cam_points_at_the_region_that_drives_the_target_class(nhwc, method):
    model = TinyCNN(nhwc)
    # Model thử chỉ có 2 kênh nên phải chỉ rõ layout. Đoán tự động dành cho đặc trưng thật (nhiều kênh hơn kích thước lưới).
    with G.GradCAM(model, model.layers[0], method=method, layout="nhwc" if nhwc else "nchw") as cam:
        maps, logits = cam(_image(), [0])
        other, _ = cam(_image(), [1])
    assert maps.shape == (1, 16, 16) and logits.shape == (1, 2)
    assert maps.min() >= 0 and maps.max() == pytest.approx(1.0)
    assert maps[0, :6, :6].mean() > maps[0, 10:, 10:].mean()
    assert other[0, 10:, 10:].mean() > other[0, :6, :6].mean()


def test_cam_works_with_frozen_weights_and_rejects_bad_targets():
    model = TinyCNN()
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    with torch.no_grad(), G.GradCAM(model, model.layers[0], layout="nchw") as cam:
        maps, _ = cam(_image(), [0])
        assert maps.max() == pytest.approx(1.0)
        with pytest.raises(ValueError):
            cam(_image(), [0, 1])


def test_hook_is_removed_on_close():
    model = TinyCNN()
    cam = G.GradCAM(model, model.layers[0])
    cam.close()
    assert not model.layers[0]._forward_hooks


def test_to_nchw_handles_tokens_and_layouts():
    assert G.to_nchw(torch.zeros(2, 49, 8)).shape == (2, 8, 7, 7)
    assert G.to_nchw(torch.zeros(2, 7, 7, 768)).shape == (2, 768, 7, 7)
    assert G.to_nchw(torch.zeros(2, 64, 7, 7)).shape == (2, 64, 7, 7)
    assert G.to_nchw(torch.zeros(2, 4, 4, 2), layout="nhwc").shape == (2, 2, 4, 4)
    with pytest.raises(ValueError):
        G.to_nchw(torch.zeros(2, 50, 8))
    with pytest.raises(ValueError):
        G.to_nchw(torch.zeros(2, 7, 7, 8), layout="bad")


def test_swin_target_layer_requires_layers():
    assert isinstance(G.swin_target_layer(TinyCNN()), nn.Identity)
    with pytest.raises(ValueError):
        G.swin_target_layer(nn.Linear(2, 2))


def test_map_comparisons():
    a = np.zeros((10, 10))
    a[:3, :3] = 1.0
    b = a.copy()
    c = np.zeros((10, 10))
    c[7:, 7:] = 1.0
    assert G.top_iou(a, b, 0.09) == 1.0 and G.top_iou(a, c, 0.09) == 0.0
    assert G.cam_correlation(a, b) == pytest.approx(1.0) and np.isnan(G.cam_correlation(a, np.zeros((10, 10))))
    middle = np.zeros((10, 10))
    middle[4:6, 4:6] = 1.0
    assert G.center_energy(middle) == 1.0 and G.center_energy(c, 0.15) < 0.5
    with pytest.raises(ValueError):
        G.top_region(a, 0)


def test_select_cases_finds_each_kind_and_spreads_over_families():
    labels = np.array([0, 1, 2, 1, 0, 1] * 5)
    names = ["blur_s3", "noise_s3", "blur_s1"]
    images = len(labels)
    none = np.tile(labels, (4, 1))
    selector = none.copy()
    retrained = none.copy()
    none[1, :6] = (labels[:6] + 1) % 3  # blur_s3: 6 ảnh sai khi không xử lý
    selector[1, :3] = (labels[:3] + 1) % 3  # bộ chọn sửa ảnh 3..5, không sửa 0..2
    retrained[1, :6] = labels[:6]  # huấn luyện lại sửa cả sáu
    selector[2, 10:12] = (labels[10:12] + 1) % 3  # noise_s3: bộ chọn làm hỏng ảnh 10, 11
    none[3, :] = (labels + 1) % 3  # mức 1 bị bỏ qua khi severity = 3
    cases = G.select_cases(labels, names, {"none": none, "selector": selector, "retrained": retrained}, small_class=1, per_kind=10, seed=0)
    counts = cases.groupby("kind").size().to_dict()
    assert counts["selector_fixes"] == 3 and counts["selector_breaks"] == 2 and counts["retrained_fixes"] == 3
    assert set(cases.query("kind == 'small_class_miss'")["image"]) == {1, 3, 5}
    assert set(cases["severity"]) == {3}
    limited = G.select_cases(labels, names, {"none": none, "selector": selector, "retrained": retrained}, 1, per_kind=1, seed=0)
    assert limited.groupby("kind").size().max() == 1
    assert len(G.select_cases(labels, names, {"none": none, "selector": selector, "retrained": retrained}, 1, 5, severity=None)) > len(cases)


def test_default_settings_and_validation(tmp_path):
    settings = G.load_settings()
    assert settings["cam"]["methods"][0] == "gradcam"
    bad = {**settings, "cam": {**settings["cam"], "top_fraction": 0}}
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(bad, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError):
        G.load_settings(path)
