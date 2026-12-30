"""Demo web: chọn ảnh lá sầu riêng, làm hỏng nếu muốn, chạy các phương pháp của đề tài và xem bằng chứng (task 7.2).

    python app/demo.py            # mở http://127.0.0.1:7860
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gradio as gr
from PIL import Image

from app import views
from app.evidence import ALL, Saved, draw, file_sha256, load_durian, load_mendeley, recorded_sha256
from app.methods import METHODS, MODEL_KEYS, Runner
from src.inference import CONFIG_PATH, DurianLeafService, InvalidImage, open_image, to_array

CLEAN = "clean"
# 14 kiểu của benchmark, mô hình huấn luyện lại bằng ảnh suy giảm đã thấy lúc train.
FAMILIES = {
    "blur": "Mờ", "motion_blur": "Mờ chuyển động", "lowres": "Phân giải thấp", "noise": "Nhiễu", "sensor_noise": "Nhiễu cảm biến",
    "jpeg": "Nén JPEG", "brightness_dark": "Tối", "lowlight": "Thiếu sáng", "brightness_bright": "Quá sáng", "contrast_low": "Tương phản thấp",
    "contrast_high": "Tương phản cao", "glare": "Chói", "shadow": "Bóng đổ", "color_cast": "Lệch màu",
}
# Chín họ mới của bộ v2, chưa mô hình nào được học.
NEW_FAMILIES = {
    "inc_brightness": "Tăng sáng", "inc_impulse_noise": "Nhiễu xung", "inc_motion_blur": "Mờ chuyển động", "inc_snow": "Tuyết", "inc_defocus_blur": "Mờ mất nét",
    "inc_zoom_blur": "Mờ do zoom", "inc_frost": "Sương giá", "cbar_checkerboard_cutout": "Che ô bàn cờ", "cbar_cocentric_sine_waves": "Sóng sin đồng tâm",
}
NAMES = {**FAMILIES, **NEW_FAMILIES}
LEVELS = [("Nhẹ", 1), ("Vừa", 2), ("Nặng", 3)]
SOURCES = {"durian": "888 ảnh test DurianLDD", "mendeley": "1676 ảnh Mendeley", "own": "bộ ảnh"}
MANUAL, RANDOM = "Chọn thủ công", "Ngẫu nhiên"

# Gradio đọc `__theme` từ địa chỉ trang lúc khởi động. Thiếu thì tải lại kèm `light`, để máy đang dùng giao diện tối vẫn thấy nền trắng.
HEAD = """<script>(() => { const url = new URL(location.href);
if (!url.searchParams.has('__theme')) { url.searchParams.set('__theme', 'light'); location.replace(url); } })();</script>"""

# Font mặc định của Gradio vẽ lệch một số chữ khi đi cùng tiếng Việt (ví dụ chữ A đậm), nên dùng font có sẵn của máy.
FONTS = ["Segoe UI", "Arial", "sans-serif"]
STYLE = """
.gradio-container{max-width:1280px!important;margin:auto!important}
.step h2{font-size:17px;margin:0;padding:0}
.col{border:1px solid #dde3df;border-radius:10px;padding:12px!important;background:#fff}
.v,.v *{color:#1c2b20!important}.v{font-size:15px;line-height:1.45}
.v figure{margin:0 0 12px}.v figure img{width:100%;max-width:250px;display:block;margin:0 auto;border-radius:8px}
.v figcaption{text-align:center;margin-top:4px}.v figcaption span{font-size:13px;color:#5d6b61!important}
.v .truth{background:#eef6ef;border:1px solid #b9d8be;border-radius:8px;padding:8px 12px;margin-bottom:10px;text-align:center;font-size:17px}
.v .empty{border:2px dashed #c9d3cc;border-radius:10px;padding:40px 18px;text-align:center;color:#5d6b61!important}
.v h2{font-size:19px;margin:8px 0}.v h3{font-size:16px;margin:0}.v h4{font-size:14px;margin:0 0 8px}
.v table{width:100%;border-collapse:collapse;font-size:14px}.v td,.v th{border:1px solid #dde3df;padding:6px 8px;text-align:left}
.v th{background:#f4f7f5}.v tr.head td{background:#f4f7f5}
.v .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(285px,1fr));gap:14px;margin-top:14px;align-items:start}
.v .card{border:1px solid #cdd6d0;border-radius:10px;padding:14px;background:#fff;min-width:0}
.v .how{color:#5d6b61!important;font-size:13px;margin:4px 0 10px}
.v .pred{font-size:20px;font-weight:800;margin-bottom:8px}
.v .ok,.v .ok *{color:#1f6b2c!important}.v .bad,.v .bad *{color:#c22323!important}.v .warn{color:#9a5b00!important;font-size:13px}
.v .bar{display:grid;grid-template-columns:1fr auto;gap:2px 8px;font-size:13.5px;margin-top:6px}
.v .bar b{font-variant-numeric:tabular-nums}.v .bar i{grid-column:1/3;display:block;height:7px;border-radius:3px;background:#a9b5ad;min-width:2px}
.v .bar.top i{background:#3f9a4d}
.v .proofs{border-top:1px solid #dde3df;margin-top:12px;padding-top:10px}
.v .flow{display:flex;flex-wrap:wrap;gap:4px;align-items:center;font-size:12px}.v .flow span{background:#f1f4f2;border-radius:5px;padding:2px 6px}
.v .flow em{font-style:normal;color:#8a968e!important}
.v .used{display:flex;gap:10px;align-items:center;margin-top:10px;font-size:13px}.v .used img{width:96px;border-radius:6px}
.v .proof{font-size:13px;background:#f4f7f5;border-radius:6px;padding:6px 8px;margin:10px 0 0}
.v details{margin-top:10px;font-size:13px}.v details table{font-size:12.5px;margin-top:6px}
"""


def condition_name(family: str | None, severity: int) -> str:
    return CLEAN if family is None else f"{family}_s{int(severity)}"


def describe(family: str | None, severity: int) -> str:
    if family is None:
        return "Không làm hỏng"
    return f"{NAMES[family]}, mức {dict((value, name.lower()) for name, value in LEVELS)[int(severity)]}"


def build(service: DurianLeafService) -> gr.Blocks:
    labels = service.config["labels"]
    settings = service.config["samples"]
    mendeley_cfg = service.config["mendeley"]
    pools = {"durian": load_durian(settings), "mendeley": load_mendeley(mendeley_cfg)}
    test_files = [ROOT / path for path in settings["test_predictions"]]
    saved = Saved(test_files, ROOT / mendeley_cfg["predictions"])
    runner = Runner(service)
    count = int(settings["shown"])
    rules = service.selector.selector.rules
    checkpoints = {name: service.config[MODEL_KEYS[name]]["checkpoint"] for name in runner.models}
    kinds = [family for family in NAMES if family in FAMILIES or service.unseen]
    choices = [(NAMES[name] + ("" if name in FAMILIES else " (kiểu mới, chưa học)"), name) for name in kinds]

    def pictures(shown: list) -> list[tuple[str, str]]:
        return [(item.path, labels[item.label]) for item in shown]

    def detail(family: str | None, severity: int) -> str:
        """Tham số thật của kiểu hỏng, để người xem kiểm lại được trong file cấu hình."""
        if family is None:
            return "Ảnh chỉ được cắt vuông và đưa về 224×224."
        spec, seed = (service.conditions, service.seed) if family in FAMILIES else (service.unseen, service.unseen_seed)
        spec = spec[condition_name(family, severity)]
        params = ", ".join(f"{key}={value}" for key, value in spec.items() if key != "type")
        return f"Điều kiện {condition_name(family, severity)}: phép {spec.get('type', family)}, {params}, seed {seed}"

    def tensors(current: dict, family: str | None, severity: int) -> tuple[Any, Any]:
        clean = service.prepare(current["image"])
        return clean, clean if family is None else service.degrade(clean, condition_name(family, severity))

    def preview(current: dict | None, family: str | None, severity: int) -> str:
        if current is None:
            return views.empty("Chọn một ảnh ở cột bên trái.")
        try:
            clean, degraded = tensors(current, family, severity)
        except InvalidImage as error:
            raise gr.Error(str(error)) from error
        return views.images(to_array(clean), to_array(degraded), current["truth"], describe(family, severity), detail(family, severity), labels)

    waiting = views.empty("Kết quả hiện ở đây sau khi bạn chọn ảnh và bấm <b>Suy luận</b>.")

    def update(current: dict | None, spoil: bool, mode: str, chosen: str, rolled: str | None, severity: int) -> tuple[Any, ...]:
        """Mọi thay đổi về ảnh hoặc kiểu hỏng đều vẽ lại ảnh và xóa kết quả cũ."""
        family = None if not spoil else chosen if mode == MANUAL else rolled
        return preview(current, family, severity), family, waiting

    def reroll() -> tuple[str, str]:
        family = random.choice(kinds)
        return family, f"Đã bốc: **{NAMES[family]}**" + ("" if family in FAMILIES else " (kiểu mới, chưa học)")

    def switch(source: str) -> tuple[Any, ...]:
        samples = pools.get(source, [])
        shown = draw(samples, ALL, count, random.Random(int(settings["seed"]))) if samples else []
        classes = [("Mọi lớp", ALL), *((labels[key], key) for key in labels if any(item.label == key for item in samples))]
        missing = ""
        if source == "mendeley" and not samples:
            missing = (f"**Máy này chưa có ảnh Mendeley.** Tải [bộ v4]({mendeley_cfg['url']}) (CC BY 4.0), giải nén vào "
                       f"`{mendeley_cfg['image_root']}/` rồi mở lại demo.")
        return (shown, gr.Gallery(value=pictures(shown), selected_index=None, visible=bool(samples)), gr.Dropdown(choices=classes, value=ALL, visible=bool(samples)),
                gr.Button(visible=bool(samples)), gr.Markdown(missing, visible=bool(missing)), gr.Image(value=None, visible=source == "own"), None)

    def redraw(source: str, label: str) -> tuple[Any, ...]:
        shown = draw(pools[source], label, count, random.Random())
        return shown, gr.Gallery(value=pictures(shown), selected_index=None), None

    def pick(source: str, shown: list, event: gr.SelectData) -> dict:
        item = shown[event.index]
        return {"image": open_image(item.path), "truth": item.label, "source": source, "key": item.key}

    def own_image(image: Image.Image | None) -> dict | None:
        return None if image is None else {"image": image, "truth": None, "source": "own", "key": None}

    def infer(current: dict | None, family: str | None, severity: int, main: list[str], fixed: list[str]) -> str:
        if current is None:
            raise gr.Error("Chọn một ảnh trước.")
        methods = [key for key in METHODS if key in (*main, *fixed)]
        if not methods:
            raise gr.Error("Chọn ít nhất một phương pháp.")
        _, degraded = tensors(current, family, severity)
        runs = runner.run(degraded, methods)
        condition, source = condition_name(family, severity), current["source"]
        evidence = {key: {"accuracy": saved.accuracy(source, condition, METHODS[key]),
                          "saved": saved.prediction(source, condition, METHODS[key], current["key"])} for key in methods}
        return views.results(runs, current["truth"], labels, checkpoints, rules, evidence, describe(family, severity), SOURCES[source],
                             float(service.config["low_confidence"]))

    def models_table() -> str:
        rows = ["| Mô hình | Cách huấn luyện | File | Mã băm SHA-256 | So với bản đã đánh giá |", "|---|---|---|---|---|"]
        trained = {"reference": "Lật, xoay, chuẩn hóa ImageNet", "degradation": "Thêm ảnh suy giảm theo 14 kiểu", "trivialaugment": "Thêm TrivialAugment"}
        for name, file in checkpoints.items():
            local = file_sha256(ROOT / service.config["checkpoint_dir"] / file)
            recorded = recorded_sha256(test_files, file)
            same = "trùng" if local == recorded else "khác file (xem dòng đối chiếu dự đoán ở mỗi kết quả)"
            rows.append(f"| Swin-Tiny, {name} | {trained[name]} | `{file}` | `{local[:12]}…` | {same} |")
        parameters = sum(item.numel() for item in service.reference.parameters()) / 1e6
        return (f"Mỗi mô hình là Swin-Tiny (`swin_tiny_patch4_window7_224`, khoảng {parameters:.1f} triệu tham số), trọng số khởi tạo từ ImageNet, "
                f"train trên 3105 ảnh DurianLDD. Đang chạy trên **{service.device.type.upper()}**.\n\n" + "\n".join(rows))

    first = draw(pools["durian"], ALL, count, random.Random(int(settings["seed"]))) if pools["durian"] else []
    available = runner.available()
    main_choices = [(METHODS[key]["name"], key) for key in available if METHODS[key]["group"] == "main"]
    fixed_choices = [(METHODS[key]["name"], key) for key in available if METHODS[key]["group"] == "fixed"]

    with gr.Blocks(title="Nhận diện bệnh lá sầu riêng") as page:
        current, family, rolled, shown = gr.State(), gr.State(), gr.State(), gr.State(first)
        gr.Markdown("# Nhận diện bệnh lá sầu riêng khi ảnh kém chất lượng\nChọn ảnh → làm hỏng nếu muốn → chọn phương pháp → **Suy luận**.")
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=300, elem_classes="col"):
                gr.Markdown("## 1. Dữ liệu", elem_classes="step")
                source = gr.Radio([("Test DurianLDD", "durian"), ("Mendeley", "mendeley"), ("Ảnh của bạn", "own")], value="durian", show_label=False)
                kind = gr.Dropdown([("Mọi lớp", ALL), *((name, key) for key, name in labels.items())], value=ALL, label="Lọc theo lớp")
                missing = gr.Markdown(visible=False)
                gallery = gr.Gallery(pictures(first), columns=2, height=300, allow_preview=False, show_label=False, object_fit="cover", buttons=[],
                                     interactive=False)
                other = gr.Button("Bốc ảnh khác", size="sm")
                own = gr.Image(type="pil", label="Ảnh lá của bạn", sources=["upload", "webcam", "clipboard"], height=300, visible=False)
                spoil = gr.Checkbox(label="Làm hỏng ảnh", value=False)
                with gr.Column(visible=False) as spoil_box:
                    mode = gr.Radio([MANUAL, RANDOM], value=MANUAL, show_label=False)
                    chosen = gr.Dropdown(choices, value="blur", label="Kiểu hỏng (một kiểu)")
                    with gr.Column(visible=False) as random_box:
                        rolled_text = gr.Markdown()
                        again = gr.Button("Bốc kiểu khác", size="sm")
                    severity = gr.Radio(LEVELS, value=3, label="Mức độ")
            with gr.Column(scale=4, min_width=280, elem_classes="col"):
                gr.Markdown("## 2. Ảnh", elem_classes="step")
                view = gr.HTML(preview(None, None, 3))
            with gr.Column(scale=4, min_width=280, elem_classes="col"):
                gr.Markdown("## 3. Phương pháp", elem_classes="step")
                main = gr.CheckboxGroup(main_choices, value=[key for _, key in main_choices], label="Các cách của đề tài")
                gr.Markdown("\n".join(f"- **{METHODS[key]['name']}:** {METHODS[key]['how']}" for _, key in main_choices))
                with gr.Accordion("Đối chứng: luôn xử lý một kiểu", open=False):
                    fixed = gr.CheckboxGroup(fixed_choices, value=[], show_label=False)
                    gr.Markdown("Ảnh nào cũng áp cùng một kỹ thuật. Dùng để thấy vì sao cần bộ chọn.")
                button = gr.Button("Suy luận", variant="primary", size="lg")
        output = gr.HTML(waiting)
        with gr.Accordion("Chương trình đang dùng gì", open=False):
            gr.Markdown(models_table())
        gr.Markdown("Mô hình chỉ biết 5 lớp và luôn chọn một trong 5 lớp đó. Trên ảnh từ nguồn khác (Mendeley), macro F1 giảm từ 0,969 xuống 0,756. "
                    "Kết quả chỉ để tham khảo, không thay cho chẩn đoán của chuyên gia.")

        inputs = [current, spoil, mode, chosen, rolled, severity]
        outputs = [view, family, output]

        def refresh(event: Any) -> Any:
            return event.then(update, inputs, outputs)

        source_outputs = [shown, gallery, kind, other, missing, own, current]
        refresh(source.change(switch, source, source_outputs))
        refresh(kind.input(redraw, [source, kind], [shown, gallery, current]))
        refresh(other.click(redraw, [source, kind], [shown, gallery, current]))
        refresh(gallery.select(pick, [source, shown], current))
        refresh(own.input(own_image, own, current))
        refresh(spoil.change(lambda on: gr.Column(visible=on), spoil, spoil_box))
        switched = mode.change(lambda value: (gr.Dropdown(visible=value == MANUAL), gr.Column(visible=value == RANDOM)), mode, [chosen, random_box])
        refresh(switched.then(reroll, None, [rolled, rolled_text]))
        refresh(again.click(reroll, None, [rolled, rolled_text]))
        refresh(chosen.input(lambda: None))
        refresh(severity.input(lambda: None))
        button.click(infer, [current, family, severity, main, fixed], output)
        main.change(lambda: waiting, None, output)
        fixed.change(lambda: waiting, None, output)
    return page


def theme() -> gr.themes.Base:
    # Phải bọc tên font trong `gr.themes.Font`. Truyền chuỗi thì Gradio lỗi ở bước so theme lúc launch (chỉ khi bật analytics).
    return gr.themes.Default(primary_hue="green", font=[gr.themes.Font(name) for name in FONTS])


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
    roots = [str(ROOT / service.config[key]["image_root"]) for key in ("samples", "mendeley")]
    build(service).launch(server_port=args.port, share=args.share, allowed_paths=roots, head=HEAD, css=STYLE, theme=theme())


if __name__ == "__main__":
    main()
