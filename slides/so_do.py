"""Vẽ ba sơ đồ của slide dưới dạng SVG. Chạy ở thư mục gốc của repo:

    python slides/so_do.py      # ghi slides/assets/so-do/*.svg (đã nhúng ảnh)

Quy ước: các bước nằm trên một hàng ngang, đọc từ trái sang phải, mũi tên chỉ đi thẳng, mỗi bước một hình lớn. Không dùng icon có sẵn.
Chỉ khung ngoài có viền, bên trong dùng chữ màu và vạch mảnh.
"""

import base64
import re
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAVY, RED, INK, ORANGE, PURPLE, BROWN = "#1c4396", "#b5203c", "#33584c", "#f0a35c", "#5b3a86", "#6b4a00"
W = 1816
BLUE, AMBER, GRAY, GREEN = "#2c5aa0", "#b85c12", "#5a5f66", "#1f6b2c"


def text(cx, y, lines, size=27, color=PURPLE, weight=800, anchor="middle", gap=1.2, style=""):
    lines = [lines] if isinstance(lines, str) else lines
    return "".join(f'<text x="{cx}" y="{y + i * size * gap:.1f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" {style}>{escape(line)}</text>'
                   for i, line in enumerate(lines))


def box(x, y, w, h, title, size=26):
    """Khung nét đứt của một bước, tên bước nằm trên nền be ở góc trái."""
    tag = (sum(8 if c in " :I" else 18 for c in title) + 40) * size / 26
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#fafeff" stroke="{NAVY}" stroke-width="3" stroke-dasharray="9 6"/>'
            f'<rect x="{x + 13}" y="{y + 13}" width="{tag:.0f}" height="42" fill="#fbeee7"/>' + text(x + 26, y + 43, title, size, RED, 800, "start", style='font-style="italic"'))


def go(x1, y, x2):
    """Mũi tên cam giữa các bước trong cùng một khung."""
    return f'<path d="M{x1} {y}H{x2 - 4}" stroke="{ORANGE}" stroke-width="4" fill="none" marker-end="url(#cam)"/>'


def link(d):
    """Mũi tên xanh nét đứt nối các khung."""
    return f'<path d="{d}" stroke="{NAVY}" stroke-width="3.5" stroke-dasharray="9 6" stroke-linejoin="round" fill="none" marker-end="url(#xanh)"/>'


def photo(name, cx, cy, size, color="#33584c"):
    x, y = cx - size / 2, cy - size / 2
    return (f'<image href="assets/img/{name}.jpg" x="{x}" y="{y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="1.5"/>')


def cylinder(cx, cy, w, h, label):
    x, r, top = cx - w / 2, w * .13, cy - h / 2
    return (f'<g fill="#fffdf6" stroke="{NAVY}" stroke-width="3.5"><path d="M{x} {top + r}v{h - 2 * r}a{w / 2} {r} 0 0 0 {w} 0v-{h - 2 * r}"/>'
            f'<ellipse cx="{cx}" cy="{top + r}" rx="{w / 2}" ry="{r}"/></g>' + text(cx, cy + r + 10, label, 27, RED, 900))


FROZEN, LEARNED = ("#dbe4f3", "#3d5a8f"), ("#ffdcb5", "#b8651a")


def model(cx, cy, colors=FROZEN):
    """Mô hình vẽ thành mạng nơ-ron. Xanh: giữ nguyên. Cam, có mũi tên vòng từ đầu ra về đầu vào: học lại, trọng số được cập nhật."""
    fill, line = colors
    layers = [[(cx + dx, cy + (i - (n - 1) / 2) * 33) for i in range(n)] for dx, n in ((-72, 3), (-24, 4), (24, 4), (72, 3))]
    edges = "".join(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" for a, b in zip(layers, layers[1:]) for x1, y1 in a for x2, y2 in b)
    nodes = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10"/>' for layer in layers for x, y in layer)
    out = f'<path d="{edges}" stroke="{line}" stroke-width="1.4" opacity=".55" fill="none"/><g fill="{fill}" stroke="{line}" stroke-width="2.6">{nodes}</g>'
    if colors is LEARNED:
        out += f'<path d="M{cx + 72} {cy - 52}C{cx + 62} {cy - 104} {cx - 62} {cy - 104} {cx - 71} {cy - 55}" stroke="{line}" stroke-width="4" fill="none" marker-end="url(#vong)"/>'
    return out


def output(cx, cy):
    """Đầu ra: xác suất của năm lớp, lớp cao nhất được tô đậm."""
    out = f'<path d="M{cx - 56} {cy - 58}V{cy + 58}" stroke="{INK}" stroke-width="2.5"/>'
    for i, wide in enumerate((14, 24, 104, 9, 17)):
        out += f'<rect x="{cx - 54}" y="{cy - 52 + i * 22}" width="{wide}" height="15" fill="{"#c2410c" if wide == 104 else "#c9bfb2"}"/>'
    return out


# Tỉ lệ dự đoán theo từng lớp thật, mô hình gốc không xử lý, gộp 42 điều kiện trên tập test (reports/final_eval/final_eval_seen.npz).
CONFUSION = ((.80, .02, .03, .02, .13), (.07, .79, .03, .01, .09), (.0, .0, .97, .02, .01), (.01, .01, .05, .89, .03), (.01, .0, .08, .01, .90))


def matrix(cx, cy, cell=27):
    x, y = cx - 2.5 * cell, cy - 2.5 * cell
    mix = lambda v: "#" + "".join(f"{round(a + (b - a) * min(1, v ** .6)):02x}" for a, b in ((247, 24), (250, 78), (253, 148)))
    return "".join(f'<rect x="{x + j * cell}" y="{y + i * cell}" width="{cell}" height="{cell}" fill="{mix(v)}" stroke="#fff" stroke-width="1.5"/>' for i, row in enumerate(CONFUSION) for j, v in enumerate(row)) + \
        f'<rect x="{x}" y="{y}" width="{5 * cell}" height="{5 * cell}" fill="none" stroke="{INK}" stroke-width="2"/>'


def focus(cx, cy, w, h):
    """Nền nhấn cho khâu bị can thiệp."""
    return f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="14" fill="#dff1e0"/>'


def wrap(height, body, label):
    prefix = f"m{height}"  # mỗi sơ đồ một bộ mũi tên riêng, vì cả ba nằm chung một trang
    marks = "".join(f'<marker id="{prefix}-{name}" viewBox="0 0 10 10" refX="7" refY="5" markerUnits="userSpaceOnUse" markerWidth="20" markerHeight="20" orient="auto">'
                    f'<path d="{shape}" fill="{fill}" stroke="{stroke}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>'
                    for name, shape, fill, stroke in (("cam", "M2 1.5L8 5L2 8.5", "none", ORANGE), ("xanh", "M2 1.5L8 5L2 8.5Z", NAVY, NAVY), ("vong", "M2 1.5L8 5L2 8.5", "none", LEARNED[1])))
    body = body.replace("url(#", f"url(#{prefix}-").replace('<clipPath id="', f'<clipPath id="{prefix}-')
    return (f'<svg class="sodo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" font-family="Nunito,Segoe UI,sans-serif" role="img" '
            f'aria-label="{escape(label)}"><defs>{marks}</defs>{body}</svg>')


def rule(x1, x2, y, color="#d5dbe4", width=2):
    return f'<path d="M{x1} {y}H{x2}" stroke="{color}" stroke-width="{width}"/>'


def pair(cx, cy, first, second, word):
    """Hai mục xếp trên dưới, ở giữa là một từ nối kẹp giữa hai vạch mảnh. Mỗi mục là (chữ, màu)."""
    return (text(cx, cy - 40, first[0], 28, first[1], 900) + rule(cx - 96, cx - 30, cy - 1) + text(cx, cy + 7, word, 23, "#7a8494", 700) + rule(cx + 30, cx + 96, cy - 1)
            + text(cx, cy + 62, second[0], 28, second[1], 900))


def halves(cx, cy, size):
    """Một ảnh chia đôi: nửa trái là ảnh gốc, nửa phải là ảnh thiếu sáng."""
    x, y = cx - size / 2, cy - size / 2
    return (photo("s_sach", cx, cy, size) + f'<clipPath id="nua"><rect x="{cx}" y="{y}" width="{size / 2}" height="{size}"/></clipPath><g clip-path="url(#nua)">' + photo("s_lowlight", cx, cy, size)
            + f'</g><path d="M{cx} {y}V{y + size}" stroke="#fff" stroke-width="5"/>')


def tilt(name, cx, cy, size, angle):
    """Ảnh xoay nhẹ quanh tâm, để xếp chồng thành một xấp ảnh."""
    return f'<g transform="rotate({angle} {cx} {cy})">' + photo(name, cx, cy, size) + "</g>"


def small(drawing, cx, cy, scale):
    """Thu nhỏ một hình vẽ quanh tâm (cx, cy)."""
    return f'<g transform="translate({cx} {cy}) scale({scale}) translate({-cx} {-cy})">{drawing}</g>'


def quy_trinh():
    """Phương pháp nghiên cứu: một đường chính, tách thành hai nhánh (xử lý ảnh, huấn luyện lại) rồi gộp lại ở bước đánh giá. Nhiều hình, ít chữ."""
    widths, gap, mid = (270, 270, 520, 270, 270), 53, 344
    left = [2 + sum(widths[:i]) + gap * i for i in range(5)]
    right = [x + w for x, w in zip(left, widths)]
    cx = [x + w / 2 for x, w in zip(left, widths)]
    top, low, height = 2, 362, 324
    branch_mid = (top + height / 2, low + height / 2)

    def badge(c, y, label):
        w = len(label) * 14 + 34
        return f'<rect x="{c - w / 2}" y="{y}" width="{w}" height="40" rx="8" fill="#14301c"/>' + text(c, y + 28, label, 23, "#fff", 700)

    def step(i, title, label):
        return box(left[i], 118, widths[i], 452, title, 24) + (badge(cx[i], 520, label) if label else "")

    o = step(0, "DỮ LIỆU", "") + step(1, "ẢNH HỎNG", "RQ1") + step(3, "ĐÁNH GIÁ", "") + step(4, "KIỂM CHỨNG", "RQ4")
    o += tilt("d_tao", cx[0] - 38, 248, 112, -9) + tilt("d_chay", cx[0] + 38, 262, 112, 8) + tilt("d_ray", cx[0], 312, 112, -2)
    o += text(cx[0], 456, "4.437 ảnh", 27) + text(cx[0], 488, "5 lớp bệnh", 27)
    o += "".join(photo(n, cx[1] + dx, 246 + dy, 100) for n, dx, dy in (("s_blur", -55, 0), ("s_lowlight", 55, 0), ("s_noise", -55, 110), ("s_jpeg", 55, 110)))
    o += text(cx[1], 456, "14 kiểu × 3 mức", 27) + text(cx[1], 488, "= 42 điều kiện", 27)
    o += matrix(cx[3], 290, 34) + text(cx[3], 456, "Macro F1", 27) + text(cx[3], 488, "888 ảnh test", 27)
    for k, (name, label) in enumerate((("u_snow", ["Kiểu ảnh", "hỏng mới"]), ("ngoai", ["Nguồn", "ảnh khác"]))):
        y = 236 + k * 124
        o += photo(name, left[4] + 66, y, 92) + text(left[4] + 126, y - 2, label, 25, GREEN, 900, "start", gap=1.15)
    o += text(cx[4], 488, "Còn đúng không?", 27)
    o += box(left[2], top, widths[2], height, "XỬ LÝ ẢNH", 24) + box(left[2], low, widths[2], height, "HUẤN LUYỆN LẠI", 24)

    def lane(y, photos, tool, net, note, label):
        step_w, gap_w, photo_w, net_w = 130, 26, 84, 98
        x = left[2] + 24
        items = [("photo", photo_w, photos[0]), ("tool", step_w, tool), ("photo", photo_w, photos[1]), ("net", net_w, net)]
        out, centers = "", []
        for kind, w, what in items:
            centers.append(x + w / 2)
            x += w + gap_w
        out += photo(photos[0], centers[0], y, photo_w) + focus(centers[1], y, step_w, 70) + text(centers[1], y + 8, tool, 24, GREEN, 900)
        out += photo(photos[1], centers[2], y, photo_w) + small(model(centers[3], y, net), centers[3], y, .6)
        for (c1, w1), (c2, w2) in zip(zip(centers, (photo_w, step_w, photo_w)), zip(centers[1:], (step_w, photo_w, net_w))):
            out += go(c1 + w1 / 2 + 6, y, c2 - w2 / 2 - 6)
        return out + text(cx[2], y + 84, note, 27) + badge(cx[2], y + 106, label)

    o += lane(branch_mid[0] - 10, ("s_blur", "p_blur"), "Bộ chọn", FROZEN, "Giữ nguyên mô hình", "RQ2, RQ3")
    o += lane(branch_mid[1] - 10, ("s_sach", "s_noise"), "Biến đổi ảnh", LEARNED, "Mô hình học lại", "RQ2")
    for i in (0, 1):
        o += link(f"M{right[i]} {mid}H{left[i + 1] - 5}")
    o += "".join(link(f"M{right[1]} {mid}H{right[1] + 26}V{y}H{left[2] - 5}") for y in branch_mid)
    o += "".join(link(f"M{right[2]} {y}H{right[2] + 26}V{mid}H{left[3] - 5}") for y in branch_mid)
    o += link(f"M{right[3]} {mid}H{left[4] - 5}")
    return wrap(688, o, "Phương pháp nghiên cứu: dữ liệu, tạo ảnh hỏng, hai nhánh xử lý ảnh và huấn luyện lại, đánh giá bằng macro F1, kiểm chứng với kiểu ảnh hỏng mới và nguồn ảnh khác")


def hai_huong():
    h1, h2, b = 290, 402, 318
    cx = (170, 542, 914, 1286, 1658)
    leaf = lambda name: lambda c, y: photo(name, c, y, 140)

    def chon(c, y):
        """Bộ chọn: ba ảnh có lỗi khác nhau, mỗi ảnh được gán một cách xử lý riêng."""
        o = focus(c, y, 292, 150)
        for dx, name, tag, color in ((-100, "s_noise", "khử nhiễu", BLUE), (0, "s_blur", "làm nét", AMBER), (100, "s_lowlight", "để nguyên", GRAY)):
            o += photo(name, c + dx, y - 22, 74) + text(c + dx, y + 48, tag, 20, color, 800)
        return o

    def strip(c, y, names, label):
        """Một cách tạo thêm ảnh: dải ảnh biến đổi và tên cách đó."""
        o = focus(c, y, 292, 96)
        for dx, name in zip((-108, -36, 36, 108), names):
            o += photo(name, c + dx, y, 62)
        return o + text(c, y + 76, label, 25, "#1f6b2c", 800)

    def elbow(x1, y1, x2, y2, xm):
        return f'<path d="M{x1} {y1}H{xm}V{y2}H{x2 - 4}" stroke="{ORANGE}" stroke-width="4" fill="none" stroke-linejoin="round" marker-end="url(#cam)"/>'

    y1 = 140
    o = box(2, 2, W - 4, h1, "HƯỚNG 1: XỬ LÝ ẢNH")
    o += "".join(go(c + left, 2 + y1, d - right) for c, d, left, right in zip(cx, cx[1:], (100, 162, 100, 100), (162, 100, 100, 82)))
    o += leaf("s_blur")(cx[0], 2 + y1) + chon(cx[1], 2 + y1) + leaf("p_blur")(cx[2], 2 + y1) + model(cx[3], 2 + y1) + output(cx[4], 2 + y1)
    o += "".join(text(c, 2 + y1 + 100, t, 28, gap=1.12) for c, t in zip(cx, ("ảnh hỏng", "Bộ chọn", "ảnh đã xử lý", "mô hình giữ nguyên", "tên bệnh")))
    o += text(cx[3], 2 + 271, "tham số cố định", 23, FROZEN[1], 700)

    o += box(2, b, W - 4, h2, "HƯỚNG 2: HUẤN LUYỆN LẠI")
    ya, yb = b + 150, b + 290
    ym = (ya + yb) // 2
    o += leaf("s_sach")(cx[0], ym) + text(cx[0], ym + 100, "ảnh để học", 28)
    o += strip(cx[1], ya, ("s_color_cast", "s_contrast_high", "s_glare", "s_shadow"), "TrivialAugment") + strip(cx[1], yb, ("s_noise", "s_blur", "s_lowlight", "s_jpeg"), "Tăng cường suy giảm")
    o += text(cx[1], b + 74, "Data augmentation", 27, GREEN, 900, gap=1)
    left, right, xm1, xm2 = cx[0] + 100, cx[1] - 162, cx[0] + 160, cx[2] - 175
    o += "".join(elbow(left, ym, right, y, xm1) for y in (ya, yb))
    o += "".join(f'<path d="M{cx[1] + 162} {y}H{xm2}V{ym}" stroke="{ORANGE}" stroke-width="4" fill="none" stroke-linejoin="round"/>' for y in (ya, yb))
    o += go(xm2, ym, cx[2] - 100 + 0) if False else f'<path d="M{xm2} {ym}H{cx[2] - 100}" stroke="{ORANGE}" stroke-width="4" fill="none" marker-end="url(#cam)"/>'
    o += model(cx[2], ym, LEARNED) + text(cx[2], ym + 100, "mô hình học lại", 28) + text(cx[2], ym + 130, "tham số được huấn luyện lại", 23, LEARNED[1], 700)
    o += go(cx[2] + 100, ym, cx[3] - 100) + leaf("s_blur")(cx[3], ym) + text(cx[3], ym + 100, "dự đoán trên ảnh hỏng", 28)
    o += go(cx[3] + 100, ym, cx[4] - 82) + output(cx[4], ym) + text(cx[4], ym + 100, "tên bệnh", 28)
    return wrap(b + h2 + 2, o, "Hướng 1 sửa ảnh trước khi đưa vào mô hình giữ nguyên. Hướng 2 tách thành hai cách tạo thêm ảnh, TrivialAugment và tăng cường suy giảm, rồi cho mô hình học lại và dự đoán trên ảnh hỏng")


def bo_chon():
    rows, mid = (134, 246, 358), 246
    o = photo("s_noise", 92, mid, 180) + text(92, mid + 130, "ảnh vào", 28) + link(f"M184 {mid}H232")
    o += box(238, 2, 262, 440, "ĐẶC TRƯNG") + link(f"M500 {mid}H550") + box(556, 2, 380, 440, "QUYẾT ĐỊNH") + box(1010, 2, 280, 440, "XỬ LÝ")
    for i, (y, color, trait, condition, action) in enumerate(zip(rows, (BLUE, AMBER, GRAY), ("Mức nhiễu", "Độ sáng", "Độ mờ"), ("Nhiễu cao, đủ sáng", "Mờ, ít nhiễu", "Còn lại"), ("Khử nhiễu", "Làm nét", "Giữ nguyên"))):
        o += text(369, y + 10, trait, 30, BROWN, 800) + text(586, y + 10, f"{i + 1}.  {condition}", 30, color, 800, "start") + text(1150, y + 10, action, 31, color, 900)
        o += link(f"M936 {y}H1004")
        if i:
            o += rule(268, 470, y - 56) + rule(586, 906, y - 56) + rule(1040, 1260, y - 56)
    o += link(f"M1290 {mid}H1352") + model(1453, mid) + text(1450, mid + 130, "Swin-Tiny", 28) + link(f"M1552 {mid}H1630") + output(1716, mid) + text(1716, mid + 130, "tên bệnh", 28)
    return wrap(446, o, "Bộ chọn đo nhiễu, độ sáng, độ mờ, xét lần lượt ba trường hợp rồi khử nhiễu, làm nét hoặc giữ nguyên ảnh trước khi đưa vào Swin-Tiny")


SO_DO = {"1_quy_trinh": quy_trinh, "2_hai_huong": hai_huong, "3_bo_chon": bo_chon}


def embed(svg):
    """Nhúng ảnh vào SVG để dùng được ngoài thư mục slides."""
    return re.sub(r'href="(assets/[^"]+)"', lambda m: f'href="data:image/jpeg;base64,{base64.b64encode((HERE / m[1]).read_bytes()).decode()}"', svg)


if __name__ == "__main__":
    for name, draw in SO_DO.items():
        (HERE / f"assets/so-do/{name}.svg").write_text(embed(draw()), encoding="utf-8")
        print(name)
