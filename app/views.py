"""Dựng HTML cho phần ảnh và phần kết quả của demo. Chỉ nhận dữ liệu, không chạy mô hình."""

from __future__ import annotations

import base64
import html
import io
from typing import Any, Mapping, Sequence

import numpy as np
from PIL import Image

from app.methods import METHODS, Run

ACTIONS = {
    "keep": "giữ nguyên ảnh",
    "unsharp_strong": "làm nét mạnh (unsharp mask)",
    "unsharp_mild": "làm nét nhẹ (unsharp mask)",
    "bilateral_wide": "khử nhiễu mạnh (bilateral)",
    "bilateral_narrow": "khử nhiễu nhẹ (bilateral)",
}
FEATURES = {"noise_sigma": "Độ nhiễu (noise_sigma)", "luma_mean": "Độ sáng trung bình (luma_mean)", "mscn_var": "Độ chi tiết cục bộ (mscn_var)"}
RULES = {"noise": "Luật 1: ảnh bị nhiễu", "blur": "Luật 2: ảnh bị mờ"}


def percent(value: float) -> str:
    return f"{value * 100:.1f}%".replace(".", ",")


def number(value: float) -> str:
    return f"{value:.4f}".replace(".", ",")


def picture(image: np.ndarray) -> str:
    buffer = io.BytesIO()
    Image.fromarray(image).save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def images(original: np.ndarray, degraded: np.ndarray, truth: str | None, condition: str, detail: str, labels: Mapping[str, str]) -> str:
    """Ảnh gốc, ảnh đem đi suy luận và nhãn đúng."""
    name = "Không biết (ảnh bạn tải lên)" if truth is None else html.escape(labels[truth])
    return (f'<div class="v"><div class="truth">Nhãn đúng: <b>{name}</b></div>'
            f'<figure><img src="{picture(original)}" alt="Ảnh gốc"><figcaption>Ảnh gốc</figcaption></figure>'
            f'<figure><img src="{picture(degraded)}" alt="Ảnh đem suy luận"><figcaption>Ảnh đem suy luận: <b>{html.escape(condition)}</b>'
            f"<br><span>{html.escape(detail)}</span></figcaption></figure></div>")


def empty(text: str) -> str:
    return f'<div class="v"><div class="empty">{text}</div></div>'


def _verdict(label: str, truth: str | None) -> str:
    if truth is None:
        return ""
    return '<span class="ok">✓ đúng</span>' if label == truth else '<span class="bad">✗ sai</span>'


def _bars(run: Run, labels: Mapping[str, str], truth: str | None) -> str:
    rows = []
    for name, value in sorted(run.probabilities.items(), key=lambda pair: -pair[1]):
        mark = " (nhãn đúng)" if name == truth else ""
        rows.append(f'<div class="bar{" top" if name == run.label else ""}"><span>{html.escape(labels[name])}{mark}</span><b>{percent(value)}</b>'
                    f'<i style="width:{value * 100:.1f}%"></i></div>')
    return "".join(rows)


def _flow(run: Run, checkpoint: str) -> str:
    steps = ["Ảnh 224×224"]
    action = METHODS[run.method]["action"]
    if action == "selector":
        steps += ["Đo đặc trưng", f"Bộ chọn: {ACTIONS[run.action]}"]
    elif action is not None:
        steps.append(ACTIONS[action].capitalize())
    steps += ["Chuẩn hóa ImageNet", f"Swin-Tiny ({checkpoint})", "Softmax 5 lớp"]
    return '<div class="flow">' + "<em>→</em>".join(f"<span>{html.escape(step)}</span>" for step in steps) + "</div>"


def _rules(run: Run, rules: Sequence[Any]) -> str:
    """Bảng cho thấy từng luật của bộ chọn: giá trị đo được, ngưỡng, điều kiện có thỏa không."""
    rows, fired = [], None
    for rule in rules:
        holds = [bool(clause.holds(np.array(run.features[clause.feature]))) for clause in rule.clauses]
        status = "không khớp"
        if fired is not None:
            status = "không xét, luật trước đã khớp"
        elif all(holds):
            fired, status = rule.name, f"<b>khớp → {ACTIONS[rule.action]}</b>"
        rows.append(f'<tr class="head"><td colspan="3">{RULES.get(rule.name, rule.name)}: {status}</td></tr>')
        for clause, ok in zip(rule.clauses, holds):
            sign = "≥" if clause.op == ">=" else "≤"
            rows.append(f"<tr><td>{FEATURES.get(clause.feature, clause.feature)}</td><td>{number(run.features[clause.feature])} (cần {sign} {number(clause.threshold)})</td>"
                        f'<td>{"✓" if ok else "✗"}</td></tr>')
    end = "" if fired else "<p>Không luật nào khớp, nên bộ chọn <b>giữ nguyên ảnh</b>.</p>"
    return f"<table>{''.join(rows)}</table>{end}"


def results(runs: Sequence[Run], truth: str | None, labels: Mapping[str, str], checkpoints: Mapping[str, str], rules: Sequence[Any],
            evidence: Mapping[str, Mapping[str, Any]], condition: str, dataset: str, low_confidence: float) -> str:
    """Bảng tổng hợp rồi một thẻ cho mỗi phương pháp. `evidence[phương pháp]` có `accuracy` (đúng, tổng) và `saved` (lớp đã đoán lúc đánh giá)."""
    classes = list(runs[0].probabilities)
    summary, cards = [], []
    for run in runs:
        method, proof = METHODS[run.method], evidence.get(run.method, {})
        accuracy, saved = proof.get("accuracy"), proof.get("saved")
        rate = f"{percent(accuracy[0] / accuracy[1])} ({accuracy[0]}/{accuracy[1]})" if accuracy else "chưa đo"
        summary.append(f"<tr><td>{method['name']}</td><td><b>{html.escape(labels[run.label])}</b> {_verdict(run.label, truth)}</td>"
                       f"<td>{percent(run.probabilities[run.label])}</td><td>{rate}</td></tr>")

        check = ""
        if saved is not None:
            same = saved == run.index
            check = (f'<p class="proof">{"✓ Trùng" if same else "✗ KHÁC"} với dự đoán đã lưu cho đúng ảnh này ở lần đánh giá: '
                     f"<b>{html.escape(labels[classes[saved]])}</b></p>")
        extra = ""
        if method["action"] == "selector":
            extra = f"<details open><summary>Vì sao bộ chọn quyết định vậy</summary>{_rules(run, rules)}</details>"
        note = '<p class="warn">Độ tin cậy thấp, nên chụp lại ảnh.</p>' if run.probabilities[run.label] < low_confidence else ""
        changed = "Ảnh sau xử lý" if run.action not in (None, "keep") else "Ảnh vào mô hình"
        cards.append(f'<div class="card"><h3>{method["name"]}</h3><p class="how">{method["how"]}</p>'
                     f'<div class="pred">{html.escape(labels[run.label])} {_verdict(run.label, truth)}</div>{note}{_bars(run, labels, truth)}'
                     f'<div class="proofs"><h4>Bằng chứng</h4>{_flow(run, checkpoints[method["model"]])}'
                     f'<div class="used"><img src="{picture(run.image)}" alt="{changed}"><span>{changed}<br>Xử lý ảnh {run.preprocess_ms:.1f} ms<br>'
                     f"Mô hình {run.model_ms:.1f} ms</span></div>{check}{extra}</div></div>")
    return (f'<div class="v"><h2>Kết quả</h2><table class="sum"><tr><th>Phương pháp</th><th>Dự đoán cho ảnh này</th><th>Độ tin cậy</th>'
            f"<th>Đúng trên cả {html.escape(dataset)}, {html.escape(condition.lower())}</th></tr>{''.join(summary)}</table>"
            f'<div class="cards">{"".join(cards)}</div></div>')
