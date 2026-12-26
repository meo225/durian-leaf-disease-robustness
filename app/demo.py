"""Demo web: tải ảnh lá sầu riêng, so sánh trước và sau xử lý (task 7.2).

    python app/demo.py            # mở http://127.0.0.1:7860
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gradio as gr
from PIL import Image

from src.inference import CONFIG_PATH, DurianLeafService, InvalidImage, Result

ACTIONS = {
    "keep": "Giữ nguyên ảnh",
    "unsharp_strong": "Làm nét (unsharp, σ 1, cường độ 3)",
    "unsharp_mild": "Làm nét nhẹ (unsharp, σ 2, cường độ 1)",
    "bilateral_wide": "Khử nhiễu (bilateral, cửa sổ 7)",
    "bilateral_narrow": "Khử nhiễu (bilateral, cửa sổ 5)",
}
BRANCHES = {"none": "Mô hình tham chiếu, không xử lý", "selector": "Mô hình tham chiếu + bộ chọn", "retrained": "Huấn luyện lại trên ảnh suy giảm"}
FAMILIES = {
    "brightness_dark": "Tối", "brightness_bright": "Quá sáng", "contrast_low": "Tương phản thấp", "contrast_high": "Tương phản cao", "blur": "Mờ",
    "noise": "Nhiễu", "glare": "Chói", "shadow": "Bóng đổ", "lowlight": "Thiếu sáng", "motion_blur": "Mờ chuyển động", "sensor_noise": "Nhiễu cảm biến",
    "jpeg": "Nén JPEG", "lowres": "Độ phân giải thấp", "color_cast": "Lệch màu",
}
KEEP_CLEAN = "none"


def percent(value: float) -> str:
    return f"{value * 100:.1f}%".replace(".", ",")


def summary_rows(result: Result, labels: dict[str, str]) -> list[list[str]]:
    return [[BRANCHES[key], labels[item.label], percent(item.confidence), f"{item.latency_ms:.0f} ms"] for key, item in result.predictions.items()]


def advice(result: Result, labels: dict[str, str]) -> str:
    """Kết luận ngắn: bộ chọn đã làm gì, và có nên chụp lại không."""
    chosen = result.predictions["selector"]
    lines = [f"**Kết quả: {labels[chosen.label]}** (độ tin cậy {percent(chosen.confidence)}).", f"Bộ chọn: {ACTIONS[result.action]}."]
    if chosen.low_confidence:
        lines.append("⚠️ **Độ tin cậy thấp, nên chụp lại ảnh** rõ nét và đủ sáng hơn.")
    if len({item.label for item in result.predictions.values()}) > 1:
        lines.append("Các nhánh cho kết quả khác nhau, xem bảng bên dưới.")
    return "\n\n".join(lines)


def build(service: DurianLeafService) -> gr.Blocks:
    labels = service.config["labels"]

    def run(image: Image.Image | None, family: str, severity: int) -> tuple[Any, ...]:
        if image is None:
            raise gr.Error("Hãy tải lên một ảnh lá sầu riêng.")
        try:
            tensor = service.prepare(image)
        except InvalidImage as error:
            raise gr.Error(str(error)) from error
        if family != KEEP_CLEAN:
            tensor = service.degrade(tensor, f"{family}_s{int(severity)}")
        result = service.analyze(tensor)
        chosen = result.predictions["selector"].probabilities
        return (advice(result, labels), result.original, result.processed, summary_rows(result, labels), {labels[k]: v for k, v in chosen.items()},
                [[name, f"{value:.4f}".replace(".", ",")] for name, value in result.features.items()])

    with gr.Blocks(title="Nhận diện bệnh lá sầu riêng") as page:
        gr.Markdown("# Nhận diện bệnh lá sầu riêng khi chất lượng ảnh thay đổi\n"
                    "Tải ảnh một chiếc lá. Demo so sánh dự đoán trên ảnh gốc với dự đoán sau khi bộ chọn xử lý ảnh.")
        with gr.Row():
            with gr.Column(scale=1):
                upload = gr.Image(type="pil", label="Ảnh lá", sources=["upload", "webcam", "clipboard"], height=300)
                family = gr.Dropdown([("Không, dùng ảnh gốc", KEEP_CLEAN), *((name, key) for key, name in FAMILIES.items())], value=KEEP_CLEAN,
                                     label="Giả lập ảnh hỏng (để trình diễn)")
                severity = gr.Slider(1, 3, value=3, step=1, label="Mức hỏng")
                button = gr.Button("Phân tích", variant="primary")
            with gr.Column(scale=2):
                verdict = gr.Markdown()
                with gr.Row():
                    before = gr.Image(label="Trước xử lý", height=260, interactive=False)
                    after = gr.Image(label="Sau bộ chọn", height=260, interactive=False)
                table = gr.Dataframe(headers=["Nhánh", "Dự đoán", "Độ tin cậy", "Thời gian"], label="So sánh các nhánh", interactive=False)
                scores = gr.Label(label="Xác suất từng lớp (sau bộ chọn)")
                with gr.Accordion("Đặc trưng chất lượng ảnh", open=False):
                    features = gr.Dataframe(headers=["Đặc trưng", "Giá trị"], interactive=False)
        gr.Markdown("Mô hình chỉ biết 5 lớp của DurianLDD và luôn chọn một trong 5 lớp đó, kể cả với ảnh không phải lá sầu riêng. Trên bộ ảnh ngoài, macro F1 "
                    "giảm từ 0,969 xuống 0,756. Kết quả chỉ để tham khảo, không thay cho chẩn đoán của chuyên gia.")
        button.click(run, [upload, family, severity], [verdict, before, after, table, scores, features], api_name="analyze")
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
    build(service).launch(server_port=args.port, share=args.share)


if __name__ == "__main__":
    main()
