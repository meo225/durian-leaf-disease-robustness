"""Demo web: chọn ảnh lá sầu riêng trong tập test (hoặc tải ảnh lên), so sánh dự đoán trước và sau xử lý (task 7.2).

    python app/demo.py            # mở http://127.0.0.1:7860
"""

from __future__ import annotations

import argparse
import base64
import csv
import html
import io
import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gradio as gr
import numpy as np
from PIL import Image

from src.inference import CONFIG_PATH, DurianLeafService, InvalidImage, Prediction, Result, open_image, to_array

ACTIONS = {
    "keep": "giữ nguyên ảnh",
    "unsharp_strong": "làm nét ảnh",
    "unsharp_mild": "làm nét nhẹ",
    "bilateral_wide": "khử nhiễu",
    "bilateral_narrow": "khử nhiễu nhẹ",
}
CLEAN = "clean"
# Thứ tự hiển thị: ảnh gốc, rồi nhóm bộ chọn xử lý được, rồi các họ còn lại.
FAMILIES = {
    CLEAN: "Ảnh gốc", "blur": "Mờ", "motion_blur": "Mờ chuyển động", "lowres": "Phân giải thấp", "noise": "Nhiễu", "sensor_noise": "Nhiễu cảm biến",
    "jpeg": "Nén JPEG", "brightness_dark": "Tối", "lowlight": "Thiếu sáng", "brightness_bright": "Quá sáng", "contrast_low": "Tương phản thấp",
    "contrast_high": "Tương phản cao", "glare": "Chói", "shadow": "Bóng đổ", "color_cast": "Lệch màu",
}
ORDER = list(FAMILIES)
# Chín họ mới của bộ v2. Bốn họ đầu là họ chỉ mở ở đánh giá cuối.
NEW_FAMILIES = {
    "inc_brightness": "Tăng sáng", "inc_impulse_noise": "Nhiễu xung", "inc_motion_blur": "Mờ chuyển động", "inc_snow": "Tuyết", "inc_defocus_blur": "Mờ mất nét",
    "inc_zoom_blur": "Mờ do zoom", "inc_frost": "Sương giá", "cbar_checkerboard_cutout": "Che ô bàn cờ", "cbar_cocentric_sine_waves": "Sóng sin đồng tâm",
}
NEW_ORDER = list(NEW_FAMILIES)
NAMES = {**FAMILIES, **NEW_FAMILIES}
LEVELS = [("Nhẹ", 1), ("Vừa", 2), ("Nặng", 3)]
LEVEL_NAMES = {value: name.lower() for name, value in LEVELS}
ALL = "all"

STYLE = """<style>
.luoi .grid-wrap{overflow:hidden;max-height:none;height:auto}
.luoi .caption-label{left:0;right:0;bottom:0;max-width:100%;white-space:normal;text-align:center;font-size:12px;line-height:1.2;padding:3px 4px;border-radius:0}
@media(min-width:900px){#ket-qua{position:sticky;top:12px;align-self:flex-start}}
.buoc{display:flex;align-items:center;gap:10px;color:#1c2b20;font-size:15px}.buoc *{color:inherit}
.buoc b{flex:none;width:30px;height:30px;border-radius:50%;display:grid;place-items:center;font-size:16px;background:#d96a10;color:#fff}.buoc strong{font-size:19px;font-weight:700}
.buoc.xong b{background:#1f6b2c}.buoc.xong span{color:#1f6b2c;font-weight:600}.buoc.cho{color:#5d6b61}.buoc.cho b{background:#dfe5e0;color:#4b5d50}
.cho-kq{border:2px dashed #b9c6bc;border-radius:10px;padding:70px 24px;text-align:center;font-size:18px;color:#4b5d50}
.kq{color:#1c2b20;font-size:16px;line-height:1.45}.kq *{color:inherit}
.kq .tom{background:#e6f7e8;border:1px solid #90cc98;border-radius:10px;padding:12px 16px;margin-bottom:14px;font-size:18px}
.kq .tom.xau{background:#fdebe6;border-color:#e9a48a}
.kq .the{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
.kq .t{background:#fff;border:1px solid #c5d0c7;border-radius:10px;padding:14px}
.kq .t h3{font-size:16px;font-weight:700;margin:0}.kq .t .nhe{color:#4b5d50;font-size:14px;margin:0 0 10px}
.kq .t img{width:100%;max-width:300px;display:block;margin:0 auto 12px;border-radius:6px}
.kq .nhan{font-size:21px;font-weight:800;line-height:1.25}.kq .dung{color:#1f6b2c}.kq .sai{color:#c22323}
.kq .h{display:grid;grid-template-columns:1fr auto;gap:3px 8px;align-items:end;font-size:13.5px;line-height:1.25;margin-top:8px}
.kq .h i{grid-row:2;grid-column:1/3;display:block;height:7px;border-radius:3px;background:#9aa79d;min-width:2px}.kq .h.cao i{background:#57a862}.kq .h b{text-align:right;font-variant-numeric:tabular-nums}
.kq .test{margin-top:14px;background:#fff;border:1px solid #c5d0c7;border-radius:10px;padding:12px 16px}
</style>"""


@dataclass(frozen=True)
class Sample:
    path: str
    label: str


def percent(value: float) -> str:
    return f"{value * 100:.1f}%".replace(".", ",")


def load_samples(config: Mapping[str, Any]) -> list[Sample]:
    """Ảnh của tập được chọn theo manifest đã khóa. Máy không có dữ liệu thì trả về danh sách rỗng, demo chỉ còn phần tải ảnh lên."""
    manifest, folder = ROOT / config["manifest"], ROOT / config["image_root"]
    if not manifest.is_file():
        return []
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["split"] == config["split"]]
    return [Sample(str(folder / row["image_path"]), row["class_name"]) for row in rows if (folder / row["image_path"]).is_file()]


def draw(samples: Sequence[Sample], label: str, count: int, rng: random.Random) -> list[Sample]:
    """Bốc ngẫu nhiên. Khi xem mọi lớp thì chia đều số ảnh cho các lớp."""
    if label != ALL:
        pool = [item for item in samples if item.label == label]
        return rng.sample(pool, min(count, len(pool)))
    classes = sorted({item.label for item in samples})
    return [item for name in classes for item in draw(samples, name, count // len(classes), rng)]


def load_test_accuracy(paths: Sequence[Path]) -> dict[str, tuple[int, int, int, int]]:
    """Theo điều kiện: số ảnh test đoán đúng khi không xử lý, khi có bộ chọn, của mô hình huấn luyện lại, và tổng số ảnh. Lấy từ dự đoán đã lưu ở đánh giá cuối (P6.1)."""
    accuracy = {}
    for path in filter(Path.is_file, paths):
        with np.load(path, allow_pickle=False) as store:
            names = json.loads(str(store["meta_json"]))["predictions"]
            labels = store["labels"]
            systems = ("reference/none/42", "reference/selector/42", "retrained/degradation/42")
            correct = [(store[f"pred_{names.index(system)}"] == labels).sum(axis=1) for system in systems]
            accuracy.update({str(name): (*(int(row[k]) for row in correct), len(labels)) for k, name in enumerate(store["conditions"])})
    return accuracy


def condition_name(family: str, severity: int) -> str:
    return CLEAN if family == CLEAN else f"{family}_s{int(severity)}"


def verdict(result: Result, truth: str | None, labels: Mapping[str, str]) -> tuple[str, bool]:
    """Một câu tóm tắt, và cờ cho biết kết quả sau bộ chọn có vấn đề không."""
    before, after = result.predictions["none"], result.predictions["selector"]
    kept = result.action == "keep"
    if truth is None:
        text = "Bộ chọn giữ nguyên ảnh này." if kept else f"Bộ chọn quyết định {ACTIONS[result.action]}."
        text += f" Kết quả là <b>{html.escape(labels[after.label])}</b>."
        if after.low_confidence:
            text += " Mô hình chưa chắc chắn, nên chụp lại ảnh rõ nét và đủ sáng hơn."
        return text, after.low_confidence
    good_before, good_after = before.label == truth, after.label == truth
    if kept:
        text = f"Bộ chọn giữ nguyên ảnh này, và mô hình đoán <b>{'đúng' if good_after else 'sai'}</b>."
    else:
        outcome = {(True, True): "Trước và sau xử lý mô hình <b>đều đoán đúng</b>.", (False, True): "Nhờ vậy mô hình chuyển từ <b>sai thành đúng</b>.",
                   (True, False): "Nhưng mô hình lại chuyển từ <b>đúng thành sai</b>.", (False, False): "Nhưng mô hình <b>vẫn đoán sai</b>."}
        text = f"Bộ chọn quyết định {ACTIONS[result.action]}. {outcome[good_before, good_after]}"
    return text, not good_after


def _picture(image: np.ndarray) -> str:
    buffer = io.BytesIO()
    Image.fromarray(image).save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def _card(title: str, note: str, image: np.ndarray, item: Prediction, truth: str | None, labels: Mapping[str, str]) -> str:
    mark = "" if truth is None else (" dung" if item.label == truth else " sai")
    tail = {"": "", " dung": " ✓ đúng", " sai": " ✗ sai"}[mark]
    rows = "".join(f'<div class="h{" cao" if name == item.label else ""}"><span>{html.escape(labels[name])}</span><i style="width:{value * 100:.1f}%"></i>'
                   f"<b>{percent(value)}</b></div>" for name, value in sorted(item.probabilities.items(), key=lambda pair: -pair[1]))
    return (f'<div class="t"><h3>{title}</h3><p class="nhe">{note}</p><img src="{_picture(image)}" alt="{title}">'
            f'<div class="nhan{mark}">{html.escape(labels[item.label])}{tail}</div><p class="nhe">Độ tin cậy {percent(item.confidence)}</p>{rows}</div>')


def render(result: Result, truth: str | None, family: str, severity: int, labels: Mapping[str, str], accuracy: Mapping[str, tuple[int, int, int, int]]) -> str:
    text, bad = verdict(result, truth, labels)
    known = "" if truth is None else f"Nhãn đúng của lá này là <b>{html.escape(labels[truth])}</b>. "
    cards = [_card("Không xử lý", "Đưa thẳng ảnh vào mô hình", result.original, result.predictions["none"], truth, labels),
             _card("Có bộ chọn", f"Bộ chọn: {ACTIONS[result.action]}", result.processed, result.predictions["selector"], truth, labels)]
    if "retrained" in result.predictions:
        cards.append(_card("Mô hình huấn luyện lại", "Chưa học kiểu ảnh này" if family in NEW_FAMILIES else "Đã học trước với ảnh xấu", result.original, result.predictions["retrained"], truth, labels))
    total = accuracy.get(condition_name(family, severity))
    footer = ""
    if total:
        before, after, again, count = total
        level = "" if family == CLEAN else f", mức {LEVEL_NAMES[int(severity)]}"
        footer = (f'<div class="test"><b>Đừng chỉ nhìn một ảnh.</b> Trên cả {count} ảnh test ở tình trạng "{NAMES[family].lower()}"{level}, mô hình đoán đúng '
                  f"<b>{percent(before / count)}</b> khi không xử lý và <b>{percent(after / count)}</b> khi có bộ chọn."
                  + (f" Mô hình huấn luyện lại đoán đúng <b>{percent(again / count)}</b>." if "retrained" in result.predictions else "") + "</div>")
    return f'<div class="kq"><div class="tom{" xau" if bad else ""}">{known}{text}</div><div class="the">{"".join(cards)}</div>{footer}</div>'


def step(number: int, title: str, state: str, note: str = "") -> str:
    """Tiêu đề một bước. `state` là cho (chưa tới lượt), dang (đang chờ người dùng) hoặc xong."""
    return f'<div class="buoc {state}"><b>{"✓" if state == "xong" else number}</b><strong>{title}</strong><span>{html.escape(note)}</span></div>'


def waiting(text: str) -> str:
    return f'<div class="kq"><div class="cho-kq">{text}</div></div>'


STEP_1, STEP_2, STEP_3 = "Chọn một chiếc lá", "Chọn tình trạng ảnh", "Xem kết quả"


def headings(leaf: str | None, condition: str | None) -> tuple[str, str, str]:
    """Tiêu đề ba bước theo những gì đã chọn, để người dùng luôn biết mình đang ở đâu."""
    return (step(1, STEP_1, "xong" if leaf else "dang", leaf or "Bấm vào một ảnh bên dưới"),
            step(2, STEP_2, "xong" if condition else "dang" if leaf else "cho", condition or ("Bấm vào một kiểu bên dưới" if leaf else "Làm bước 1 trước")),
            step(3, STEP_3, "xong" if condition else "cho", "" if condition else "Hiện ra sau khi xong bước 2"))


def build(service: DurianLeafService) -> gr.Blocks:
    labels = service.config["labels"]
    settings = service.config["samples"]
    samples = load_samples(settings)
    accuracy = load_test_accuracy([ROOT / path for path in settings["test_predictions"]])
    count = int(settings["shown"])
    first = draw(samples, ALL, count, random.Random(int(settings["seed"])))
    groups = [ORDER, NEW_ORDER if service.unseen else []]

    def pictures(shown: Sequence[Sample]) -> list[tuple[str, str]]:
        return [(item.path, labels[item.label]) for item in shown]

    def degraded(tensor: Any, family: str, severity: int) -> Any:
        return tensor if family == CLEAN else service.degrade(tensor, condition_name(family, severity))

    def describe(family: str, severity: int) -> str:
        return NAMES[family] if family == CLEAN else f"{NAMES[family]}, mức {LEVEL_NAMES[int(severity)]}"

    def thumbnails(image: Image.Image, family: str | None, severity: int) -> list[Any]:
        """Lá đang chọn ở mọi tình trạng, mỗi nhóm một lưới."""
        tensor = service.prepare(image)
        return [gr.Gallery(value=[(Image.fromarray(to_array(degraded(tensor, name, severity))), NAMES[name]) for name in group],
                           selected_index=group.index(family) if family in group else None) for group in groups]

    def analyze(image: Image.Image, truth: str | None, family: str, severity: int) -> str:
        return render(service.analyze(degraded(service.prepare(image), family, severity)), truth, family, severity, labels, accuracy)

    def restart() -> tuple[Any, ...]:
        """Chưa chọn lá nào. Thứ tự trả về khớp `everything`."""
        return None, None, None, *headings(None, None), gr.Column(visible=False), gr.skip(), gr.skip(), waiting("Kết quả sẽ hiện ở đây sau khi bạn làm xong bước 1 và bước 2.")

    def take(image: Image.Image | None, truth: str | None, severity: int) -> tuple[Any, ...]:
        """Vừa chọn lá: mở bước 2 và bỏ kết quả cũ, vì chưa biết người dùng muốn xem tình trạng nào."""
        if image is None:
            return restart()
        try:
            shown = thumbnails(image, None, severity)
        except InvalidImage as error:
            raise gr.Error(str(error)) from error
        name = "Ảnh của bạn" if truth is None else labels[truth]
        return image, truth, None, *headings(name, None), gr.Column(visible=True), *shown, waiting("Đã chọn lá. Giờ bạn chọn tình trạng ảnh ở bước 2.")

    def pick(shown: list[Sample], severity: int, event: gr.SelectData) -> tuple[Any, ...]:
        item = shown[event.index]
        return take(open_image(item.path), item.label, severity)

    def pick_family(group: int) -> Any:
        def handler(image: Image.Image, truth: str | None, severity: int, event: gr.SelectData) -> tuple[Any, ...]:
            family = groups[group][event.index]
            note = describe(family, severity)
            return family, *headings("đã chọn", note)[1:], gr.Gallery(selected_index=None), analyze(image, truth, family, severity)
        return handler

    def change_level(image: Image.Image | None, truth: str | None, family: str | None, severity: int) -> tuple[Any, ...]:
        """Đổi mức: vẽ lại lưới ảnh, và chỉ cập nhật kết quả khi đã chọn tình trạng ảnh."""
        if image is None:
            return tuple(gr.skip() for _ in range(5))
        shown = thumbnails(image, family, severity)
        if family is None:
            return gr.skip(), gr.skip(), *shown, gr.skip()
        return *headings("đã chọn", describe(family, severity))[1:], *shown, analyze(image, truth, family, severity)

    def redraw(label: str) -> tuple[Any, ...]:
        shown = draw(samples, label, count, random.Random())
        return shown, gr.Gallery(value=pictures(shown), selected_index=None), *restart()

    look = {"columns": 5, "allow_preview": False, "show_label": False, "object_fit": "cover", "buttons": [], "interactive": False, "elem_classes": "luoi"}
    with gr.Blocks(title="Nhận diện bệnh lá sầu riêng") as page:
        image, truth, family, shown = gr.State(), gr.State(), gr.State(), gr.State(first)
        titles = headings(None, None)
        gr.Markdown("# Nhận diện bệnh lá sầu riêng khi ảnh kém chất lượng")
        with gr.Row():
            with gr.Column(scale=5):
                head_1 = gr.HTML(titles[0])
                if first:
                    with gr.Tab("Ảnh trong tập test"):
                        kind = gr.Radio([("Mọi lớp", ALL), *((name, key) for key, name in labels.items())], value=ALL, show_label=False, container=False)
                        leaves = gr.Gallery(pictures(first), height=236, elem_id="leaves", **look)
                        other = gr.Button("Bốc ngẫu nhiên ảnh khác", size="sm")
                        gr.Markdown(f"Ảnh được bốc ngẫu nhiên từ {len(samples)} ảnh test mà mô hình chưa từng học, không chọn sẵn ca đẹp.")
                with gr.Tab("Ảnh của bạn"):
                    own = gr.Image(type="pil", label="Tải lên, chụp hoặc dán ảnh lá", sources=["upload", "webcam", "clipboard"], height=330)
                with gr.Column(elem_id="buoc-2"):
                    head_2 = gr.HTML(titles[1])
                    with gr.Column(visible=False) as box:
                        severity = gr.Radio(LEVELS, value=3, label="Mức độ xấu")
                        with gr.Tab(f"{len(ORDER) - 1} kiểu đã học"):
                            versions = gr.Gallery(height=344, elem_id="versions", **look)
                        with gr.Tab(f"{len(NEW_ORDER)} kiểu mới, chưa học", visible=bool(groups[1])):
                            gr.Markdown("Mô hình huấn luyện lại chưa từng gặp các kiểu này. Chúng cho biết mô hình thật sự chịu được ảnh xấu, hay chỉ quen với những kiểu đã học.")
                            novel = gr.Gallery(height=236, elem_id="novel", **look)
            with gr.Column(scale=6, elem_id="ket-qua"):
                head_3 = gr.HTML(titles[2])
                output = gr.HTML(waiting("Kết quả sẽ hiện ở đây sau khi bạn làm xong bước 1 và bước 2."))
        gr.Markdown("Mô hình chỉ biết 5 lớp và luôn chọn một trong 5 lớp đó, kể cả với ảnh không phải lá sầu riêng. Trên bộ ảnh từ nguồn khác, macro F1 giảm từ 0,969 xuống "
                    "0,756. Kết quả chỉ để tham khảo, không thay cho chẩn đoán của chuyên gia.")
        gr.HTML(STYLE)
        everything = [image, truth, family, head_1, head_2, head_3, box, versions, novel, output]
        scroll = "() => setTimeout(() => document.getElementById('buoc-2').scrollIntoView({behavior: 'smooth', block: 'nearest'}), 150)"
        if first:
            leaves.select(pick, [shown, severity], everything, api_name=False).success(None, js=scroll)
            other.click(redraw, kind, [shown, leaves, *everything], api_name=False)
            kind.change(redraw, kind, [shown, leaves, *everything], api_name=False)
        own.input(lambda picture, level: take(picture, None, level), [own, severity], everything, api_name=False).success(None, js=scroll)
        severity.change(change_level, [image, truth, family, severity], [head_2, head_3, versions, novel, output], api_name=False)
        for group, (grid, opposite) in enumerate([(versions, novel), (novel, versions)]):
            grid.select(pick_family(group), [image, truth, severity], [family, head_2, head_3, opposite, output], api_name=False)
    return page


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo nhận diện bệnh lá sầu riêng.")
    parser.add_argument("--config", default=CONFIG_PATH)
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--share", action="store_true", help="tạo link công khai tạm thời của Gradio")
    args = parser.parse_args()
    try:
        service = DurianLeafService.from_config(args.config)
    except FileNotFoundError as error:
        raise SystemExit(str(error)) from error
    if service.retrained is None:
        print(f"Không có {service.config['retrained']['checkpoint']}: ẩn nhánh huấn luyện lại.")
    root = ROOT / service.config["samples"]["image_root"]
    build(service).launch(server_port=args.port, share=args.share, allowed_paths=[str(root)])


if __name__ == "__main__":
    main()
