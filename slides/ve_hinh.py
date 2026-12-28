"""Vẽ lại các biểu đồ kết quả bằng số liệu đã chạy trong reports/, với cỡ chữ đủ lớn để đọc trên slide.

    python -X utf8 slides/ve_hinh.py       # ghi slides/assets/hinh/*.png

Không chạy model, chỉ đọc CSV đã commit. Hàm lấy dữ liệu dùng lại từ src/evaluation/report_summary.py.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.evaluation import report_summary as rs

OUT = Path(__file__).resolve().parent / "assets/hinh"
FONT = 17
# Tên đầy đủ của bốn hệ, thay cho nhãn rút gọn trong report_summary (ví dụ "Suy giảm")
NAMES = {"none": "Không xử lý", "selector": "Bộ chọn xử lý ảnh",
         "trivialaugment": "Huấn luyện lại với TrivialAugment", "degradation": "Huấn luyện lại với ảnh suy giảm"}


def style():
    rs._style()
    plt.rcParams["legend.handletextpad"] = 0.3
    plt.rcParams.update({"font.size": FONT, "axes.titlesize": FONT + 1, "axes.labelsize": FONT, "xtick.labelsize": FONT, "ytick.labelsize": FONT, "legend.fontsize": FONT})


def heatmap():
    """Mức giảm macro F1 (ảnh sạch trừ suy giảm) theo kiểu và mức, tập test."""
    d = pd.read_csv(ROOT / "reports/sensitivity/sensitivity_conditions_test.csv")
    d = d[d["family"] != "clean"]
    pv = d.pivot(index="family", columns="severity", values="degradation")
    pv = pv.loc[pv[3].sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(8.2, 8.6))
    im = ax.imshow(pv.values, cmap="Reds", vmin=0, vmax=0.4, aspect="auto")
    ax.set_xticks(range(3), ["Mức 1", "Mức 2", "Mức 3"])
    ax.set_yticks(range(len(pv)), [rs.FAMILY_LABELS[f] for f in pv.index])
    ax.grid(False)
    for i in range(len(pv)):
        for j in range(3):
            v = pv.values[i, j]
            ax.text(j, i, rs.number(v, 3), ha="center", va="center", fontsize=FONT - 1, color="white" if v > 0.25 else rs.INK)
    cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.03)
    cb.set_label("Mức giảm macro F1")
    cb.ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: rs.number(v, 2)))
    rs._save(fig, OUT / "do_nhay.png")


def severity():
    scores = rs.read("final_eval/seen__condition_scores.csv")
    fig, ax = plt.subplots(figsize=(14, 7))
    for (g, s), (_, label, color) in zip((("reference", "none"), ("reference", "selector"), ("retrained", "trivialaugment"), ("retrained", "degradation")), rs.SERIES):
        c = rs._pick(scores, g, s).groupby("severity")["macro_f1"].mean()
        ax.plot(c.index, c.values, color=color, linewidth=3, marker="o", markersize=10, markeredgecolor="white", markeredgewidth=1.5)
        ax.text(3.08, c.loc[3], f"{NAMES[s]}  {rs.number(c.loc[3])}", va="center", fontsize=FONT)
    ax.set_xticks([0, 1, 2, 3], ["Ảnh sạch", "Mức 1", "Mức 2", "Mức 3"])
    ax.set_xlim(-0.15, 6.6)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Macro F1 trên test")
    rs._comma(ax.yaxis)
    rs._save(fig, OUT / "theo_muc.png")


def chon_baseline():
    """Vẽ lại biểu đồ chọn mô hình tham chiếu ở giữa kỳ: F1 ảnh sạch và mức giảm F1, trung bình 3 seed ± độ lệch chuẩn (validation)."""
    d = pd.read_csv(ROOT / "reports/baselines/seed_repeat_summary.csv")
    g = d.groupby("model").agg(f1=("clean_macro_f1", "mean"), f1_sd=("clean_macro_f1", "std"), drop=("degradation", "mean"), drop_sd=("degradation", "std"))
    order = [("convnext_tiny", "ConvNeXt-Tiny"), ("resnet50", "ResNet-50"), ("swin_tiny", "Swin-Tiny")]
    g = g.loc[[k for k, _ in order]]
    names = [n for _, n in order]
    colors = ["#4c78a8", "#f58518", "#54a24b"]  # cùng tông màu với hình ở báo cáo giữa kỳ
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 6.2))
    for ax, col, sd, title, lim, step in ((a, "f1", "f1_sd", "Macro F1 trên ảnh sạch", (0, 1.12), 0.2), (b, "drop", "drop_sd", "Mức giảm F1 khi ảnh hỏng", (0, 0.33), 0.1)):
        bars = ax.bar(names, g[col], yerr=g[sd], color=colors, capsize=8, error_kw={"lw": 2})
        for bar, v, e in zip(bars, g[col], g[sd]):
            ax.text(bar.get_x() + bar.get_width() / 2, v + e + lim[1] * 0.02, rs.number(v), ha="center", fontsize=FONT - 4, weight="bold")
        ax.set(title=title, ylim=lim)
        ax.set_xticks([])
        rs._comma(ax.yaxis, step)
        ax.grid(axis="x", visible=False)
    fig.legend(bars, names, ncols=3, loc="lower center", bbox_to_anchor=(0.5, -0.06), frameon=False, fontsize=FONT - 2)
    fig.tight_layout(w_pad=3, rect=(0, 0.06, 1, 1))
    rs._save(fig, OUT / "chon_baseline.png")


BLUE, ORANGE, GRAY = "#4c78a8", "#f58518", "#9d9d9d"


def _bar_values(ax, bars, values, errors=None, pad=0.004, signed=False):
    for bar, v, e in zip(bars, values, errors if errors is not None else [0] * len(values)):
        e = 0 if not np.isfinite(e) else e
        y = v + e + pad if v >= 0 else v - e - pad
        text = ("+" if signed and v > 0 else "") + rs.number(v)
        ax.text(bar.get_x() + bar.get_width() / 2, y, text, ha="center", va="bottom" if v >= 0 else "top", fontsize=FONT - 4)


def sau_he():
    """Macro F1 của sáu hệ trên test: 14 kiểu đã học (42 điều kiện) và 4 kiểu chưa học (12 điều kiện). Vạch lỗi là độ lệch chuẩn 3 seed."""
    table = rs.system_table().set_index("system")
    order = [("none", "Không xử lý"), ("selector", "Bộ chọn"), ("oracle_family", "Cận trên\ntheo kiểu"),
             ("baseline", "Huấn luyện\nlại cơ sở"), ("trivialaugment", "Trivial-\nAugment"), ("degradation", "Tăng cường\nsuy giảm")]
    x = np.arange(len(order)); w = 0.38
    fig, ax = plt.subplots(figsize=(15, 6.2))
    for k, (col, sd, label, color) in enumerate((("seen_f1", "seen_sd", "14 kiểu đã học", BLUE), ("unseen_f1", "unseen_sd", "4 kiểu chưa học", ORANGE))):
        v = [table.loc[s, col] for s, _ in order]; e = [table.loc[s, sd] for s, _ in order]
        bars = ax.bar(x + (k - 0.5) * w, v, w, yerr=[0 if not np.isfinite(i) else i for i in e], color=color, label=label, capsize=5, error_kw={"lw": 1.5})
        _bar_values(ax, bars, v, e, pad=0.003)
    ax.axvline(2.5, color=rs.MUTED, lw=1.2, ls=(0, (5, 3)))
    ax.text(1, 1.012, "Giữ nguyên mô hình", ha="center", va="top", color=rs.MUTED)
    ax.text(4, 1.012, "Huấn luyện lại (3 seed)", ha="center", va="top", color=rs.MUTED)
    ax.set_xticks(x, [n for _, n in order]); ax.set_ylim(0.80, 1.015); ax.set_ylabel("Macro F1 (test)")
    ax.grid(axis="x", visible=False); rs._comma(ax.yaxis)
    ax.legend(ncols=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    rs._save(fig, OUT / "sau_he.png")


def doi_nguon():
    """Macro F1 trên 4 lớp chung: validation DurianLDD so với ảnh Mendeley, cùng mô hình, không huấn luyện lại."""
    s = rs.read("external_durian/scores.csv")
    order = [("reference_v1", "none", "Không xử lý"), ("reference_v1", "selector", "Bộ chọn"), ("retrained", "baseline", "Huấn luyện\nlại cơ sở"),
             ("retrained", "trivialaugment", "Trivial-\nAugment"), ("retrained", "degradation", "Tăng cường\nsuy giảm")]
    inside = [s[(s.model == m) & (s.system == y)].in_domain_macro_f1.mean() for m, y, _ in order]
    outside = [s[(s.model == m) & (s.system == y)].macro_f1.mean() for m, y, _ in order]
    x = np.arange(len(order)); w = 0.38
    fig, ax = plt.subplots(figsize=(12, 4.9))
    for k, (v, label, color) in enumerate(((inside, "DurianLDD (ảnh sạch)", GRAY), (outside, "Mendeley (ảnh sạch, nguồn khác)", BLUE))):
        _bar_values(ax, ax.bar(x + (k - 0.5) * w, v, w, color=color, label=label), v, pad=0.004)
    ax.set_xticks(x, [n for _, _, n in order]); ax.set_ylim(0.6, 1.02); ax.set_ylabel("Macro F1, 4 lớp chung")
    ax.grid(axis="x", visible=False); rs._comma(ax.yaxis, 0.1)
    ax.legend(ncols=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    rs._save(fig, OUT / "doi_nguon.png")


def lap_lai():
    """Macro F1 trung bình 42 điều kiện trên test của sáu hệ, vẽ riêng hai khung DurianLDD và Mendeley, cùng trục tung và cùng màu theo hệ.
    DurianLDD: hệ huấn luyện lại 3 seed (trừ TA hình học 1 seed), lấy trung bình; Mendeley: 1 seed."""
    order = [("reference", "none", "Không xử lý"), ("reference", "selector", "Bộ chọn"), ("retrained", "baseline", "Huấn luyện lại cơ sở"),
             ("retrained", "trivialaugment_geometric", "TA chỉ phép hình học"), ("retrained", "trivialaugment", "TrivialAugment"),
             ("retrained", "degradation", "Tăng cường suy giảm")]
    colors = ["#9d9d9d", "#4c78a8", "#bab0ac", "#e45756", "#f58518", "#54a24b"]
    sources = (("DurianLDD (test, 3 seed)", "final_eval/seen__condition_scores.csv"), ("Mendeley (test, 1 seed)", "replication/condition_scores.csv"))
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), sharey=True)
    for ax, (title, path) in zip(axes, sources):
        d = rs.read(path)
        d = d[d.condition != "clean"]
        d["model"] = d["model"].str.replace("reference_v1", "reference")
        per_seed = d.groupby(["model", "system", "seed"]).macro_f1.mean()
        values = [per_seed.loc[(m, s)].mean() for m, s, _ in order]
        x = np.arange(len(order))
        bars = ax.bar(x, values, 0.75, color=colors, label=[name for _, _, name in order])
        _bar_values(ax, bars, values, pad=0.003)
        ax.set_xticks([])
        ax.set_title(title, fontsize=FONT + 2, pad=10, loc="center")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylim(0.80, 1.0); axes[0].set_ylabel("Macro F1, trung bình 42 điều kiện"); rs._comma(axes[0].yaxis, 0.05)
    fig.legend(*axes[0].get_legend_handles_labels(), ncols=3, loc="lower center", bbox_to_anchor=(0.5, 0.98), frameon=False, fontsize=FONT + 1)
    fig.tight_layout(w_pad=3)
    rs._save(fig, OUT / "lap_lai.png")


def nham_lan_goc():
    """Cắt hàng trên của hình gốc reports/summary/figures/confusion_test.png (mô hình tham chiếu, ảnh sạch và 42 điều kiện),
    ghép với dải nhãn trục x của chính hình đó. Không vẽ lại."""
    from PIL import Image
    im = Image.open(ROOT / "reports/summary/figures/confusion_test.png").convert("RGB")
    top, axis = im.crop((0, 0, im.width, 702)), im.crop((0, 1405, im.width, 1490))
    out = Image.new("RGB", (im.width, top.height + axis.height), "white")
    out.paste(top, (0, 0)); out.paste(axis, (0, top.height))
    out.save(OUT / "nham_lan_goc.png")


def families():
    """Biểu đồ cột nhóm như giữa kỳ: macro F1 trên test của bốn hệ theo 14 kiểu ảnh hỏng đã thấy, trung bình ba mức."""
    seen = rs._wide(rs.read("final_eval/seen__condition_scores.csv"))
    seen = seen.loc[seen.iloc[:, 0].sort_values().index]
    fig, ax = plt.subplots(figsize=(16, 5.6))
    n = len(rs.SERIES)
    x = np.arange(len(seen))
    w = 0.8 / n
    for k, (col, label, color) in enumerate(rs.SERIES):
        ax.bar(x + (k - (n - 1) / 2) * w, seen[col], w, color=color, label=NAMES[col])
    ax.set_xticks(x, seen.index, rotation=30, ha="right", rotation_mode="anchor")
    ax.set_ylim(0.7, 1.0)
    ax.set_ylabel("Macro F1 (test)")
    rs._comma(ax.yaxis, 0.05)
    ax.grid(axis="x", visible=False)
    ax.legend(ncols=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.tight_layout()
    rs._save(fig, OUT / "theo_kieu.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    style()
    for f, size in ((heatmap, 17), (families, 20), (severity, 27), (chon_baseline, 20), (nham_lan_goc, 0), (sau_he, 20), (doi_nguon, 20), (lap_lai, 20)):
        FONT = size
        style()
        f()
        print(f.__name__)
