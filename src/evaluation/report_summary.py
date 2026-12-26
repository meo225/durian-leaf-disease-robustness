"""Bảng số và biểu đồ tổng hợp cho báo cáo đồ án (task 6.4, 7.4).

Chỉ đọc CSV và npz đã commit trong `reports/`, không chạy model, không mở tập test. Mỗi dòng trong bảng ghi tập đo, số seed và file nguồn.

    python -m src.evaluation.report_summary
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "summary"
ALL = "tất cả họ"
SD_RULE = 2.5
BOOTSTRAP, BOOTSTRAP_SEED = 2000, 42
HELD_OUT = ("inc_brightness", "inc_impulse_noise", "inc_motion_blur", "inc_snow")

# Mực chữ và lưới trung tính. Ba màu đầu của bảng màu phân biệt được với người mù màu; mốc không xử lý luôn là xám.
INK, MUTED, GRID, GRAY = "#191919", "#666666", "#e4e4e4", "#8a8a8a"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
SEQUENTIAL = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#6aabf1", "#257de0", "#0e3d7e"])

SYSTEMS: list[tuple[str, str, str]] = [
    ("reference", "none", "Mô hình tham chiếu, không xử lý"),
    ("reference", "selector", "Tham chiếu + bộ chọn"),
    ("reference", "oracle_family", "Tham chiếu + oracle theo họ"),
    ("reference", "oracle_condition", "Tham chiếu + oracle theo điều kiện"),
    ("retrained", "baseline", "Baseline huấn luyện lại"),
    ("retrained", "trivialaugment", "Huấn luyện lại, TrivialAugment"),
    ("retrained", "degradation", "Huấn luyện lại, suy giảm"),
]
FAMILY_LABELS = {
    "brightness_dark": "Tối", "brightness_bright": "Quá sáng", "contrast_low": "Tương phản thấp", "contrast_high": "Tương phản cao", "blur": "Mờ",
    "noise": "Nhiễu", "glare": "Chói", "shadow": "Bóng đổ", "lowlight": "Thiếu sáng", "motion_blur": "Mờ chuyển động", "sensor_noise": "Nhiễu cảm biến",
    "jpeg": "Nén JPEG", "lowres": "Độ phân giải thấp", "color_cast": "Lệch màu", "inc_brightness": "Độ sáng (ImageNet-C)",
    "inc_impulse_noise": "Nhiễu xung", "inc_motion_blur": "Mờ chuyển động\n(ImageNet-C)", "inc_snow": "Tuyết", "cbar_checkerboard_cutout": "Che ô bàn cờ",
    "cbar_cocentric_sine_waves": "Sóng sin đồng tâm", "inc_defocus_blur": "Mờ mất nét", "inc_frost": "Sương giá", "inc_zoom_blur": "Mờ do zoom",
}


def read(path: str) -> pd.DataFrame:
    return pd.read_csv(REPORTS / path)


def family_means(scores: pd.DataFrame) -> pd.DataFrame:
    """Macro F1 theo họ (trung bình các mức) của từng hệ, từng seed. Bỏ ảnh sạch."""
    corrupted = scores[scores["family"] != "clean"]
    return corrupted.groupby(["system", "seed", "family"], as_index=False)["macro_f1"].mean()


def _group(model: str) -> str:
    return "reference" if model.startswith("reference") else model


def _pick(scores: pd.DataFrame, group: str, system: str) -> pd.DataFrame:
    chosen = scores[(scores["model"].map(_group) == group) & (scores["system"] == system)]
    if chosen.empty:
        raise KeyError(f"Không có hệ {group}/{system}.")
    return chosen


def system_table() -> pd.DataFrame:
    """Bảng chính trên test DurianLDD: ảnh sạch, 42 điều kiện đã thấy, 4 họ chưa thấy."""
    seen, unseen = read("final_eval/seen__condition_scores.csv"), read("final_eval/unseen_v2__condition_scores.csv")
    roles = read("final_eval/unseen_v2__role_summary.csv")
    metrics = read("final_eval/seen__metrics.csv")
    rows = []
    for group, system, label in SYSTEMS:
        part = _pick(seen, group, system)
        clean = part[part["family"] == "clean"].groupby("seed")["macro_f1"].mean()
        mean42 = part[part["family"] != "clean"].groupby("seed")["macro_f1"].mean()
        role = roles[(roles["group"] == group) & (roles["system"] == system) & (roles["role"] == "test")].iloc[0]
        metric = metrics[(metrics["group"] == group) & (metrics["system"] == system)]
        row: dict[str, Any] = {
            "group": group, "system": system, "label": label, "seeds": len(mean42), "clean_f1": clean.mean(), "seen_f1": mean42.mean(),
            "seen_sd": mean42.std(ddof=1) if len(mean42) > 1 else np.nan, "unseen_f1": role["mean"], "unseen_sd": role["std"],
        }
        for subset in ("clean", "corrupted"):
            chosen = metric[metric["subset"] == subset]
            for column in ("accuracy", "precision_macro", "recall_macro", "pr_auc_macro", "ece"):
                row[f"{subset}_{column}"] = chosen[column].mean() if len(chosen) else np.nan
        rows.append(row)
    if unseen[unseen["family"] != "clean"]["family"].nunique() != 9:
        raise ValueError("Bộ họ v2 phải có 9 họ.")
    return pd.DataFrame(rows)


def comparison_table() -> pd.DataFrame:
    """Các phép so sánh chính trên hai bộ dữ liệu, kèm khoảng 95% và quy tắc kết luận."""
    rows = []

    def add(name: str, dataset: str, split: str, seeds: int, delta: float, low: float, high: float, ratio: float, verdict: str, source: str) -> None:
        rows.append({"so sánh": name, "bộ dữ liệu": dataset, "tập": split, "seed": seeds, "delta": delta, "low": low, "high": high, "số lần SD": ratio,
                     "kết luận": verdict, "nguồn": source})

    def by_interval(path: str, name: str, system: str, dataset: str, split: str, seeds: int) -> None:
        table = read(path)
        row = table[(table["family"] == ALL) & (table["system"] == system)].iloc[0]
        add(name, dataset, split, seeds, row["delta"], row["low"], row["high"], np.nan, row["kết luận"], path)

    durian = "DurianLDD"
    by_interval("final_eval/seen__systems_vs_none.csv", "Bộ chọn − không xử lý, 42 điều kiện", "selector", durian, "test", 1)
    by_interval("replication/systems_vs_none.csv", "Bộ chọn − không xử lý, 42 điều kiện", "selector", "Mendeley", "test", 1)
    by_interval("final_eval/seen__retrained_selector_vs_retrained.csv", "Suy giảm + bộ chọn − suy giảm, 42 điều kiện", "degradation + bộ chọn", durian, "test", 3)

    names = {"trivialaugment − baseline": "TrivialAugment − baseline", "degradation − baseline": "Suy giảm − baseline",
             "degradation − trivialaugment": "Suy giảm − TrivialAugment"}
    path = "final_eval/seen__retrained_comparison.csv"
    table = read(path)
    table = table[table["family"] == ALL].set_index("pair")
    for pair, name in names.items():
        row = table.loc[pair]
        add(f"{name}, 42 điều kiện", durian, "test", 3, row["delta"], np.nan, np.nan, row["ratio"], row["kết luận"], path)

    # Gộp 4 họ vai trò test: CSV so sánh không có dòng này, tính lại từ trung bình và SD seed theo đúng quy tắc 2,5 SD gộp của 5.9.
    path = "final_eval/unseen_v2__role_summary.csv"
    roles = read(path)
    roles = roles[(roles["group"] == "retrained") & (roles["role"] == "test")].set_index("system")
    for pair, name in names.items():
        first, second = pair.split(" − ")
        delta = roles.loc[first, "mean"] - roles.loc[second, "mean"]
        ratio = abs(delta) / np.sqrt((roles.loc[first, "std"] ** 2 + roles.loc[second, "std"] ** 2) / 2)
        add(f"{name}, 4 họ chưa thấy", durian, "test", 3, delta, np.nan, np.nan, ratio, "vượt" if ratio > SD_RULE else "chưa kết luận", path)
    return pd.DataFrame(rows)


# --- Biểu đồ ----------------------------------------------------------------------------------------------------------------------------


def _weighted_macro_f1(labels: np.ndarray, predictions: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Macro F1 của từng lần lấy lại mẫu (hàng) và từng điều kiện (cột). `weights` là số lần mỗi ảnh được chọn."""
    classes = np.unique(labels)
    total = np.zeros((len(weights), len(predictions)))
    for name in classes:
        truth, guess = (labels == name).astype(float), (predictions == name).astype(float)
        total += 2 * (weights @ (guess * truth).T) / (weights @ guess.T + (weights @ truth)[:, None])
    return total / len(classes)


def _test_scores(scope: str, system: str, weights: np.ndarray) -> tuple[list[str], np.ndarray]:
    """Điểm bootstrap trên test, trung bình các seed của một hệ (`nhóm/hệ`)."""
    with np.load(REPORTS / "final_eval" / f"final_eval_{scope}.npz") as data:
        names = json.loads(str(data["meta_json"]))["predictions"]
        chosen = [index for index, name in enumerate(names) if name.rsplit("/", 1)[0] == system]
        scores = np.mean([_weighted_macro_f1(data["labels"], data[f"pred_{index}"], weights) for index in chosen], axis=0)
        return [str(name) for name in data["conditions"]], scores


def difficulty_table() -> pd.DataFrame:
    """Độ khó của họ bổ sung so với 14 họ gốc, khi chưa áp dụng cách cải thiện nào.

    Bộ cũ (5.5) chỉ có điểm validation trong repo nên không có khoảng tin cậy. Bộ v2 (5.8) tính trên 4 họ vai trò test, bootstrap theo cặp ảnh.
    """
    rows = []
    old_seen = read("generic_augmentation/seen_summary_val.csv").set_index("method").loc["reference"]
    calibration = json.loads((REPORTS / "unseen/validation_calibration.json").read_text(encoding="utf-8"))["conditions"]
    old = pd.Series({name: item["macro_f1"] for name, item in calibration.items()})
    for level in ("all", "1", "2", "3"):
        first = old_seen["objective"] if level == "all" else old_seen[f"level_{level}"]
        second = old.mean() if level == "all" else old[old.index.str.endswith(f"_s{level}")].mean()
        rows.append({"bộ": "cũ", "nền": "tham chiếu", "tập": "validation", "mức": level, "14 họ gốc": first, "họ bổ sung": second, "hiệu": second - first,
                     "low": np.nan, "high": np.nan})

    count = len(np.load(REPORTS / "final_eval/final_eval_seen.npz")["labels"])
    draws = np.random.default_rng(BOOTSTRAP_SEED).multinomial(count, np.full(count, 1 / count), BOOTSTRAP)
    weights = np.vstack([np.ones(count), draws]).astype(float)
    for system, label in (("reference/none", "tham chiếu"), ("retrained/baseline", "baseline huấn luyện lại")):
        seen_names, seen = _test_scores("seen", system, weights)
        new_names, new = _test_scores("unseen_v2", system, weights)
        for level in ("all", "1", "2", "3"):
            def picked(name: str) -> bool:
                return name != "clean" and (level == "all" or name.endswith(f"_s{level}"))

            first = seen[:, [picked(name) for name in seen_names]].mean(axis=1)
            second = new[:, [picked(name) and name.rsplit("_s", 1)[0] in HELD_OUT for name in new_names]].mean(axis=1)
            low, high = np.percentile((second - first)[1:], [2.5, 97.5])
            rows.append({"bộ": "v2", "nền": label, "tập": "test", "mức": level, "14 họ gốc": first[0], "họ bổ sung": second[0], "hiệu": second[0] - first[0],
                         "low": low, "high": high})
    return pd.DataFrame(rows)


def _style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK,
        "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.axisbelow": True,
        "grid.color": GRID, "grid.linewidth": 0.8, "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False, "savefig.dpi": 200,
        "figure.facecolor": "white", "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.unicode_minus": True,
    })


def _comma(axis: Any, step: float = 0.05) -> None:
    """Vạch chia đều theo `step`, dấu phẩy thập phân. Bước cố định để nhãn hai chữ số không bị làm tròn sai."""
    axis.set_major_locator(matplotlib.ticker.MultipleLocator(step))
    axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda value, _: number(value + 0.0, 2) if abs(value) > 1e-9 else "0"))


def number(value: float, decimals: int = 3) -> str:
    return f"{value:.{decimals}f}".replace(".", ",").replace("-", "−")


def _save(figure: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, bbox_inches="tight", metadata={"Software": None})
    plt.close(figure)


def plot_systems(table: pd.DataFrame, path: Path) -> None:
    """Điểm trung bình của mỗi hệ trên 42 điều kiện đã thấy và 4 họ chưa thấy. Vạch ngang là ±1 SD giữa các seed."""
    order = table[table["system"] != "oracle_condition"].reset_index(drop=True)
    figure, axes = plt.subplots(1, 2, figsize=(9.6, 3.5), sharey=True, sharex=True)
    rows = np.arange(len(order))[::-1]
    for axis, column, spread, title in ((axes[0], "seen_f1", "seen_sd", "14 họ đã thấy (42 điều kiện)"),
                                        (axes[1], "unseen_f1", "unseen_sd", "4 họ chưa thấy (12 điều kiện)")):
        for row, (_, item) in zip(rows, order.iterrows()):
            color = GRAY if item["system"] in ("none", "baseline") else BLUE
            if np.isfinite(item[spread]):
                axis.plot([item[column] - item[spread], item[column] + item[spread]], [row, row], color=color, linewidth=2, solid_capstyle="round")
            hollow = item["system"].startswith("oracle")
            axis.scatter(item[column], row, s=62, color="white" if hollow else color, edgecolors=color if hollow else "white", linewidths=1.8, zorder=3)
            offset = (item[spread] if np.isfinite(item[spread]) else 0) + 0.006
            axis.text(item[column] + offset, row, number(item[column]), va="center", fontsize=9)
        axis.set_title(title)
        axis.set_xlabel("Macro F1 trên test")
        axis.grid(axis="y", visible=False)
        axis.set_xlim(0.83, 1.0)
        axis.set_ylim(-0.6, len(order) - 0.4)
        _comma(axis.xaxis)
    axes[0].set_yticks(rows, [f"{item.label}" + (f" ({item.seeds} seed)" if item.seeds > 1 else "") for item in order.itertuples()])
    figure.tight_layout(w_pad=2.5)
    _save(figure, path)


def _family_dots(axis: Any, wide: pd.DataFrame, series: Sequence[tuple[str, str, str]]) -> None:
    rows = np.arange(len(wide))[::-1]
    for row, (_, item) in zip(rows, wide.iterrows()):
        values = item[[key for key, _, _ in series]]
        axis.plot([values.min(), values.max()], [row, row], color=GRID, linewidth=2, zorder=1)
    for key, label, color in series:
        axis.scatter(wide[key], rows, s=58, color=color, edgecolors="white", linewidths=1.4, label=label, zorder=3)
    axis.set_yticks(rows, [FAMILY_LABELS[name] for name in wide.index])
    axis.grid(axis="y", visible=False)
    _comma(axis.xaxis)


def _wide(scores: pd.DataFrame) -> pd.DataFrame:
    """Bảng họ × hệ cho bốn hệ triển khai được, trung bình seed."""
    columns = {}
    for group, system, key in (("reference", "none", "none"), ("reference", "selector", "selector"), ("retrained", "trivialaugment", "trivialaugment"),
                               ("retrained", "degradation", "degradation")):
        columns[key] = family_means(_pick(scores, group, system)).groupby("family")["macro_f1"].mean()
    return pd.DataFrame(columns).sort_values("none")


SERIES = (("none", "Không xử lý", GRAY), ("selector", "Bộ chọn", BLUE), ("trivialaugment", "TrivialAugment", ORANGE), ("degradation", "Suy giảm", AQUA))


def plot_families(path: Path) -> None:
    """Macro F1 theo từng họ: 14 họ đã thấy bên trái, 4 họ chưa thấy vai trò test bên phải."""
    seen = _wide(read("final_eval/seen__condition_scores.csv"))
    unseen = _wide(read("final_eval/unseen_v2__condition_scores.csv"))
    held_out = [name for name in unseen.index if name in HELD_OUT]
    figure, axes = plt.subplots(1, 2, figsize=(10.4, 5.2), sharex=True, gridspec_kw={"width_ratios": [1.15, 1]})
    _family_dots(axes[0], seen, SERIES)
    _family_dots(axes[1], unseen.loc[held_out], SERIES)
    axes[0].set_title("14 họ đã thấy")
    axes[1].set_title("4 họ chưa thấy")
    axes[1].set_ylim(-0.7, len(held_out) - 0.3)
    for axis in axes:
        axis.set_xlabel("Macro F1 trên test, trung bình ba mức")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper center", ncols=4, bbox_to_anchor=(0.5, 1.045), handletextpad=0.2)
    figure.tight_layout(w_pad=2)
    _save(figure, path)


def plot_severity(path: Path) -> None:
    """Macro F1 theo mức suy giảm, trung bình 14 họ."""
    scores = read("final_eval/seen__condition_scores.csv")
    figure, axis = plt.subplots(figsize=(6.6, 3.7))
    for (group, system), (_, label, color) in zip((("reference", "none"), ("reference", "selector"), ("retrained", "trivialaugment"),
                                                   ("retrained", "degradation")), SERIES):
        curve = _pick(scores, group, system).groupby("severity")["macro_f1"].mean()
        axis.plot(curve.index, curve.values, color=color, linewidth=2, marker="o", markersize=7, markeredgecolor="white", markeredgewidth=1.3)
        axis.text(3.08, curve.loc[3], f"{label}  {number(curve.loc[3])}", va="center", fontsize=9)
    axis.set_xticks([0, 1, 2, 3], ["Ảnh sạch", "Mức 1", "Mức 2", "Mức 3"])
    axis.set_xlim(-0.12, 4.15)
    axis.grid(axis="x", visible=False)
    axis.set_ylabel("Macro F1 trên test")
    _comma(axis.yaxis)
    _save(figure, path)


def plot_difficulty(table: pd.DataFrame, path: Path) -> None:
    """F1 theo mức của 14 họ gốc và họ bổ sung, khi chưa cải thiện: bộ cũ so với bộ v2."""
    panels = (("cũ", "tham chiếu", "Bộ cũ (6 họ)\nMô hình tham chiếu, validation"), ("v2", "tham chiếu", "Bộ v2 (4 họ test)\nMô hình tham chiếu, test"),
              ("v2", "baseline huấn luyện lại", "Bộ v2 (4 họ test)\nBaseline huấn luyện lại, test"))
    figure, axes = plt.subplots(1, 3, figsize=(10.2, 3.7), sharey=True)
    for axis, (version, base, title) in zip(axes, panels):
        part = table[(table["bộ"] == version) & (table["nền"] == base) & (table["mức"] != "all")]
        levels = part["mức"].astype(int)
        for column, color, label in (("14 họ gốc", GRAY, "14 họ gốc"), ("họ bổ sung", BLUE, "Họ bổ sung")):
            axis.plot(levels, part[column], color=color, linewidth=2, marker="o", markersize=7, markeredgecolor="white", markeredgewidth=1.3, label=label)
        last = part.iloc[-1]
        higher = last["họ bổ sung"] > last["14 họ gốc"]
        for column, up in (("14 họ gốc", not higher), ("họ bổ sung", higher)):
            axis.annotate(number(last[column]), (3, last[column]), xytext=(0, 9 if up else -9), textcoords="offset points", ha="center",
                          va="bottom" if up else "top", fontsize=9)
        axis.set_title(title, fontsize=10)
        axis.set_xticks([1, 2, 3], ["Mức 1", "Mức 2", "Mức 3"])
        axis.set_xlim(0.8, 3.3)
        axis.set_ylim(0.69, 1.0)
        axis.grid(axis="x", visible=False)
        _comma(axis.yaxis)
    axes[0].set_ylabel("Macro F1 khi chưa cải thiện")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper center", ncols=2, bbox_to_anchor=(0.5, 1.07))
    figure.tight_layout(w_pad=1.5)
    _save(figure, path)


def plot_confusion(path: Path) -> None:
    """Ma trận nhầm lẫn trên test, chuẩn hóa theo hàng (seed 42)."""
    table = read("final_eval/confusion.csv")
    table = table[table["scope"] == "seen"]
    panels = (("reference/none/42", "clean", "Không xử lý, ảnh sạch"), ("reference/none/42", "corrupted", "Không xử lý, 42 điều kiện"),
              ("reference/selector/42", "corrupted", "Bộ chọn, 42 điều kiện"), ("retrained/degradation/42", "corrupted", "Suy giảm, 42 điều kiện"))
    short = {"ALGAL_LEAF_SPOT": "Đốm tảo", "ALLOCARIDARA_ATTACK": "Rầy", "HEALTHY_LEAF": "Khỏe", "LEAF_BLIGHT": "Cháy lá", "PHOMOPSIS_LEAF_SPOT": "Phomopsis"}
    figure, axes = plt.subplots(2, 2, figsize=(8.8, 7.6), sharex=True, sharey=True)
    for axis, (system, subset, title) in zip(axes.flat, panels):
        chosen = table[(table["system"] == system) & (table["subset"] == subset)].set_index("true")
        matrix = chosen.loc[list(short), list(short)].to_numpy(dtype=float)
        share = matrix / matrix.sum(axis=1, keepdims=True)
        axis.imshow(share, cmap=SEQUENTIAL, vmin=0, vmax=1)
        for (row, column), value in np.ndenumerate(share):
            if value >= 0.005:
                axis.text(column, row, f"{value * 100:.0f}%", ha="center", va="center", fontsize=9, color="white" if value > 0.5 else INK)
        axis.set_title(title)
        axis.set_xticks(range(5), short.values(), fontsize=8.5)
        axis.set_yticks(range(5), short.values(), fontsize=8.5)
        axis.grid(visible=False)
        axis.spines[:].set_visible(False)
    for axis in axes[1]:
        axis.set_xlabel("Lớp dự đoán")
    for axis in axes[:, 0]:
        axis.set_ylabel("Lớp thật")
    figure.tight_layout()
    _save(figure, path)


def replication_frame() -> pd.DataFrame:
    """Hiệu trung bình 42 điều kiện trên test của hai bộ dữ liệu, kèm khoảng bootstrap 95% theo ảnh."""
    first, second = read("final_eval/seen__systems_vs_none.csv"), read("replication/systems_vs_none.csv")
    first_ci, second_ci = read("final_eval/seen__retrained_vs_baseline_ci.csv"), read("replication/retrained_comparison.csv")
    rows = []
    for name, system in (("Bộ chọn − không xử lý", "selector"), ("TrivialAugment hình học − baseline", "trivialaugment_geometric"),
                         ("TrivialAugment − baseline", "trivialaugment"), ("Suy giảm − baseline", "degradation")):
        for dataset, selected in (("DurianLDD", first if system == "selector" else first_ci), ("Mendeley", second if system == "selector" else second_ci)):
            table = selected[selected["family"] == ALL]
            # Bảng của bộ thứ hai để điểm trong cột `system`, tên phép so sánh nằm ở cột `pair`.
            key, value = ("pair", f"{system} − baseline") if "pair" in table else ("system", system)
            row = table[table[key] == value].iloc[0]
            rows.append({"name": name, "dataset": dataset, "delta": row["delta"], "low": row["low"], "high": row["high"]})
    return pd.DataFrame(rows)


def plot_replication(frame: pd.DataFrame, path: Path) -> None:
    figure, axis = plt.subplots(figsize=(8.0, 3.3))
    names = list(dict.fromkeys(frame["name"]))
    axis.axvline(0, color=MUTED, linewidth=1.2, linestyle=(0, (5, 3)))
    for dataset, color, shift in (("DurianLDD", BLUE, 0.16), ("Mendeley", ORANGE, -0.16)):
        part = frame[frame["dataset"] == dataset].set_index("name").loc[names]
        rows = np.arange(len(names))[::-1] + shift
        axis.hlines(rows, part["low"], part["high"], color=color, linewidth=2)
        axis.scatter(part["delta"], rows, s=58, color=color, edgecolors="white", linewidths=1.4, zorder=3, label=dataset)
        for row, item in zip(rows, part.itertuples()):
            axis.text(item.high + 0.002, row, ("+" if item.delta > 0 else "") + number(item.delta), va="center", fontsize=8.5,
                      bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8})
    axis.set_yticks(np.arange(len(names))[::-1], names)
    axis.grid(axis="y", visible=False)
    axis.set_xlabel("Hiệu macro F1 trung bình 42 điều kiện, khoảng bootstrap 95% theo ảnh")
    axis.set_xlim(-0.03, 0.115)
    axis.set_ylim(-0.6, len(names) - 0.4)
    _comma(axis.xaxis, 0.02)
    figure.legend(loc="upper center", ncols=2, bbox_to_anchor=(0.55, 1.0), handletextpad=0.2)
    _save(figure, path)


def plot_external(path: Path) -> None:
    """Macro F1 trong miền và ngoài miền của các hệ triển khai được."""
    scores = read("external_durian/scores.csv")
    figure, axis = plt.subplots(figsize=(7.6, 2.9))
    systems = (("reference_v1", "none", "Không xử lý"), ("reference_v1", "selector", "Bộ chọn"), ("retrained", "baseline", "Baseline huấn luyện lại"),
               ("retrained", "trivialaugment", "TrivialAugment"), ("retrained", "degradation", "Suy giảm"))
    for row, (model, system, label) in zip(range(len(systems))[::-1], systems):
        part = scores[(scores["model"] == model) & (scores["system"] == system)]
        inside, outside = part["in_domain_macro_f1"].mean(), part["macro_f1"].mean()
        axis.plot([outside, inside], [row, row], color=GRID, linewidth=2.5, zorder=1)
        axis.scatter(inside, row, s=62, color=GRAY, edgecolors="white", linewidths=1.4, zorder=3, label="Trong miền (validation DurianLDD)" if row == 0 else None)
        axis.scatter(outside, row, s=62, color=BLUE, edgecolors="white", linewidths=1.4, zorder=3, label="Ngoài miền (Mendeley)" if row == 0 else None)
        axis.text(outside - 0.007, row, number(outside), ha="right", va="center", fontsize=9)
        axis.text(inside + 0.007, row, number(inside), va="center", fontsize=9)
    axis.set_yticks(range(len(systems))[::-1], [label for _, _, label in systems])
    axis.set_xlim(0.70, 1.02)
    axis.set_ylim(-0.6, len(systems) - 0.4)
    axis.grid(axis="y", visible=False)
    axis.set_xlabel("Macro F1, 4 lớp chung")
    _comma(axis.xaxis)
    figure.legend(loc="upper center", ncols=2, bbox_to_anchor=(0.55, 1.05), handletextpad=0.2)
    _save(figure, path)


def plot_robustness_v2(path: Path) -> None:
    """Task 5.11: hiệu so với nền của từng hệ trên 5 họ chưa thấy (validation)."""
    fixed, retrained = read("robustness_v2/systems_vs_none.csv"), read("robustness_v2/retrained_vs_baseline_ci.csv")
    families = [name for name in dict.fromkeys(fixed["family"]) if name != ALL]
    figure, axis = plt.subplots(figsize=(8.0, 4.0))
    axis.axvline(0, color=MUTED, linewidth=1.2, linestyle=(0, (5, 3)))
    base = np.arange(len(families))[::-1]
    for (key, label, color), shift, table in zip(SERIES[1:], (0.24, 0.0, -0.24), (fixed, retrained, retrained)):
        part = table[table["system"] == key].set_index("family").loc[families]
        axis.hlines(base + shift, part["low"], part["high"], color=color, linewidth=2)
        axis.scatter(part["delta"], base + shift, s=52, color=color, edgecolors="white", linewidths=1.3, zorder=3, label=label)
    axis.set_yticks(base, [FAMILY_LABELS[name] for name in families])
    axis.grid(axis="y", visible=False)
    axis.set_xlabel("Hiệu macro F1 so với nền của từng hệ (validation), khoảng bootstrap 95% theo ảnh")
    _comma(axis.xaxis, 0.02)
    figure.legend(loc="upper center", ncols=3, bbox_to_anchor=(0.55, 0.98), handletextpad=0.2)
    _save(figure, path)


# --- Bảng Markdown --------------------------------------------------------------------------------------------------------------------------


def markdown_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    align = ["---"] + ["---:" if any(character.isdigit() for character in str(cell)) else "---" for cell in rows[0][1:]]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in [headers, align, *rows])


def _with_sd(mean: float, sd: float) -> str:
    return number(mean) + (f" ± {number(sd)}" if np.isfinite(sd) else "")


def build_markdown(systems: pd.DataFrame, comparisons: pd.DataFrame, difficulty: pd.DataFrame) -> str:
    baselines = read("baselines/test/baseline_test_metrics.csv")
    latency, size = read("final_eval/latency.csv"), read("final_eval/size.csv").iloc[0]
    parts = [
        "# Bảng số cho báo cáo",
        "File này do `python -m src.evaluation.report_summary` sinh ra từ các CSV trong `reports/`. Không sửa tay. Cách dùng số và tên gọi xem [README](README.md).",
        "## 1. So sánh mô hình trên ảnh sạch (Phase 3)",
        "Seed 42. Validation 444 ảnh, test 888 ảnh. Precision, Recall, F1 là trung bình macro. Mô hình được chọn trên validation, cột test chỉ để báo cáo.",
        markdown_table(["Mô hình", "F1 validation", "Accuracy", "Precision", "Recall", "F1 test", "Khoảng 95% của F1 test", "PR-AUC"],
                       [[row.label, number(row.val_f1_macro), number(row.accuracy), number(row.precision_macro), number(row.recall_macro), number(row.f1_macro),
                         f"{number(row.f1_low)} đến {number(row.f1_high)}", number(row.pr_auc_macro)] for row in baselines.itertuples()]),
    ]
    missing = {"mobilenetv3_small": "MobileNetV3-Small", "resnet50": "ResNet-50"}
    absent = [label for key, label in missing.items() if key not in set(baselines["model"])]
    if absent:
        parts.append(f"**Chưa có số test:** {', '.join(absent)}, vì thiếu checkpoint trên máy chạy. Số validation ở `reports/baselines/README.md`.")
    parts += [
        "Nguồn: `reports/baselines/test/baseline_test_metrics.csv`.",
        "## 2. Các hệ chính trên test DurianLDD (888 ảnh)",
        "Macro F1. Cột 42 điều kiện và 4 họ chưa thấy là trung bình điểm từng điều kiện. Hệ 3 seed ghi trung bình ± độ lệch chuẩn giữa các seed.",
        markdown_table(["Hệ", "Seed", "Ảnh sạch", "42 điều kiện", "4 họ chưa thấy"],
                       [[row.label, row.seeds, number(row.clean_f1), _with_sd(row.seen_f1, row.seen_sd), _with_sd(row.unseen_f1, row.unseen_sd)]
                        for row in systems.itertuples()]),
        "Nguồn: `reports/final_eval/seen__condition_scores.csv`, `reports/final_eval/unseen_v2__role_summary.csv`.",
        "## 3. Các chỉ số khác của hệ triển khai được (test)",
        "Tính trên mọi ảnh gộp lại, nên F1 suy ra từ đây khác một chút so với bảng 2. Dùng bảng này cho Accuracy, Precision, Recall, PR-AUC, ECE.",
        markdown_table(["Hệ", "Ảnh", "Accuracy", "Precision", "Recall", "PR-AUC", "ECE"],
                       [[row.label, {"clean": "sạch", "corrupted": "42 điều kiện"}[subset]]
                        + [number(getattr(row, f"{subset}_{column}")) for column in ("accuracy", "precision_macro", "recall_macro", "pr_auc_macro", "ece")]
                        for row in systems.itertuples() if np.isfinite(row.clean_accuracy) for subset in ("clean", "corrupted")]),
        "Nguồn: `reports/final_eval/seen__metrics.csv`.",
        "## 4. Các phép so sánh chính",
        "So sánh có nhiều seed kết luận khi hiệu lớn hơn 2,5 lần độ lệch chuẩn gộp. So sánh trên cùng một mô hình kết luận khi khoảng bootstrap 95% không chứa 0.",
        markdown_table(["So sánh", "Bộ dữ liệu", "Seed", "Hiệu macro F1", "Căn cứ", "Kết luận"],
                       [[row[0], row[1], row[3], ("+" if row[4] > 0 else "") + number(row[4], 4),
                         f"{number(row[7], 2)} lần SD" if np.isfinite(row[7]) else f"[{number(row[5], 4)}; {number(row[6], 4)}]", row[8]]
                        for row in comparisons.itertuples(index=False, name=None)]),
        "Nguồn: `comparisons.csv` ghi file gốc của từng dòng.",
        "## 5. Chi phí khi chạy",
        markdown_table(["Bước", "Trung vị (ms)", "p90 (ms)"], [[row.step, number(row.median_ms, 2), number(row.p90_ms, 2)] for row in latency.itertuples()]),
        f"Mô hình có {size.model_parameters / 1e6:.1f} triệu tham số, checkpoint {size.checkpoint_mb:.1f} MB. ".replace(".", ",", 1).replace("105.1", "105,1")
        + f"Bộ chọn có {int(size.selector_rules)} luật, {int(size.selector_thresholds)} ngưỡng. Đo trên Kaggle (GPU T4 cho mô hình, CPU cho xử lý ảnh), một ảnh mỗi lần.",
        "Nguồn: `reports/final_eval/latency.csv`, `reports/final_eval/size.csv`.",
        "## 6. Độ khó của họ bổ sung so với 14 họ gốc",
        "Macro F1 khi chưa áp dụng cách cải thiện nào. Hiệu dương nghĩa là họ bổ sung dễ hơn. Bộ v2 chỉ tính 4 họ vai trò test. "
        "Khoảng 95% là bootstrap theo ảnh, không gồm dao động giữa các seed. Bộ cũ không có dự đoán từng ảnh trong repo nên không có khoảng.",
        markdown_table(["Bộ họ bổ sung", "Nền", "Tập", "Mức", "14 họ gốc", "Họ bổ sung", "Hiệu", "Khoảng 95%"],
                       [[row[0], row[1], row[2], "mọi mức" if row[3] == "all" else row[3], number(row[4]), number(row[5]), ("+" if row[6] > 0 else "") + number(row[6]),
                         f"[{number(row[7])}; {number(row[8])}]" if np.isfinite(row[7]) else "không có"] for row in difficulty.itertuples(index=False, name=None)]),
        "Nguồn: `difficulty.csv`, tính từ `reports/unseen/validation_calibration.json`, `reports/generic_augmentation/seen_summary_val.csv` và `reports/final_eval/*.npz`.",
    ]
    return "\n\n".join(parts) + "\n"


def main() -> None:
    _style()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    systems, comparisons, difficulty = system_table(), comparison_table(), difficulty_table()
    systems.to_csv(OUTPUT / "systems.csv", index=False, lineterminator="\n", encoding="utf-8")
    comparisons.to_csv(OUTPUT / "comparisons.csv", index=False, lineterminator="\n", encoding="utf-8")
    difficulty.to_csv(OUTPUT / "difficulty.csv", index=False, lineterminator="\n", encoding="utf-8", float_format="%.6f")
    (OUTPUT / "tables.md").write_text(build_markdown(systems, comparisons, difficulty), encoding="utf-8", newline="\n")
    figures = OUTPUT / "figures"
    plot_systems(systems, figures / "systems_test.png")
    plot_families(figures / "families_test.png")
    plot_severity(figures / "severity_test.png")
    plot_difficulty(difficulty, figures / "difficulty_unseen.png")
    plot_confusion(figures / "confusion_test.png")
    plot_replication(replication_frame(), figures / "replication.png")
    plot_external(figures / "external_domain.png")
    plot_robustness_v2(REPORTS / "robustness_v2" / "delta_by_family.png")


if __name__ == "__main__":
    main()
