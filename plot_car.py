"""Plot descriptive distributions for the validated three-day CAR sample."""

from datetime import date

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator, PercentFormatter

from analyze import MODELED_EVENT_TYPES, ROOT, load_analyzed_events

CAR = "car_m1_p1_pp"
INK = "#20303f"
MUTED = "#536575"
NEGATIVE = "#a84939"
POSITIVE = "#257284"
MEAN = "#b06e18"
GROUP_COLORS = ("#377d8c", "#8566a2", "#ad593d")
OUTPUT = ROOT / "output/charts"


def values(events):
    return np.array([row[CAR] for row in events])


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#b9c4cd")
    ax.tick_params(colors=MUTED, length=3)
    ax.set_axisbelow(True)


def car_axis(ax, step, vertical=False):
    style(ax)
    axis = ax.yaxis if vertical else ax.xaxis
    axis.set_major_locator(MultipleLocator(step))
    axis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.grid(axis="y" if vertical else "x", color="#e6edf2", linewidth=0.8)
    zero_line = ax.axhline if vertical else ax.axvline
    zero_line(0, color=MUTED, linewidth=1, zorder=2)
    label = ax.set_ylabel if vertical else ax.set_xlabel
    label("三日累積異常報酬（CAR）")


def heading(fig, title, note):
    fig.suptitle(title, x=0.09, y=0.96, ha="left", fontsize=22, fontweight="bold")
    fig.text(0.09, 0.851, note, fontsize=11, color=MUTED)


def save(fig, name):
    fig.savefig(OUTPUT / name, dpi=160, facecolor="white")
    plt.close(fig)


def plot_histogram(events):
    car = values(events)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.9))
    fig.subplots_adjust(left=0.09, right=0.96, top=0.76, bottom=0.22, wspace=0.32)
    heading(fig, "整體 CAR 分布", f"{len(car)} 筆事件  ·  {sum(car < 0)} 筆 CAR 低於零（{np.mean(car < 0):.1%}）")
    extreme = min(events, key=lambda row: row[CAR])
    central_edges = np.arange(-10, 11, 1)
    full_edges = np.arange(5 * np.floor(car.min() / 5), 5 * np.ceil(car.max() / 5) + 1, 5)
    specifications = (
        (full_edges, 10, "全距｜每組 5 個百分點"),
        (central_edges, 5, f"中央區間｜每組 1 個百分點，區間外 {sum(abs(car) > 10)} 筆"),
    )
    for ax, (edges, step, title) in zip(axes, specifications, strict=True):
        counts, _ = np.histogram(car, edges)
        colors = [NEGATIVE if edge < 0 else POSITIVE for edge in edges[:-1]]
        ax.bar(edges[:-1], counts, width=np.diff(edges), align="edge", color=colors,
               edgecolor="white", linewidth=0.8, zorder=3)
        car_axis(ax, step)
        ax.grid(axis="y", color="#e6edf2", linewidth=0.8)
        ax.set_xlim(edges[0], edges[-1])
        ax.set_title(title, loc="left", fontsize=11, pad=10)
        ax.set_ylabel("事件筆數")
        ax.axvline(np.mean(car), color=MEAN, linestyle="--", linewidth=1.8, zorder=4)
        ax.axvline(np.median(car), color=INK, linestyle=":", linewidth=2, zorder=4)
    axes[0].text(0.65, 0.88, f"最低值 {extreme['symbol']}  {extreme[CAR]:.2f}%",
                 color=NEGATIVE, transform=axes[0].transAxes, fontsize=10)
    fig.legend(handles=[
        Line2D([], [], color=MEAN, linestyle="--", label=f"全樣本平均 {np.mean(car):.2f}%"),
        Line2D([], [], color=INK, linestyle=":", label=f"全樣本中位數 {np.median(car):.2f}%"),
    ], loc="lower center", ncols=2, bbox_to_anchor=(0.5, 0.027), frameon=False)
    save(fig, "car-distribution.png")


def plot_groups(events, groups, filename, title, note, left):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.9))
    fig.subplots_adjust(left=left, right=0.96, top=0.76, bottom=0.22, wspace=0.2)
    heading(fig, title, note)
    car = values(events)
    extreme = min(events, key=lambda row: row[CAR])
    labels = []
    rng = np.random.default_rng(52)
    for idx, (label, rows, color) in enumerate(groups):
        group = values(rows)
        labels.append(f"{label}（{len(group)} 筆）")
        jitter = rng.uniform(-0.23, 0.23, size=len(group))
        lower, upper = np.percentile(group, [25, 75])
        for ax in axes:
            ax.hlines(idx, lower, upper, color=color, alpha=0.22, linewidth=15, zorder=1)
            ax.scatter(group, idx + jitter, color=color, alpha=0.6, s=21, linewidths=0, zorder=3)
            ax.vlines(np.median(group), idx - 0.27, idx + 0.27, color=INK, linewidth=1.8, zorder=4)
            ax.scatter(np.mean(group), idx, marker="D", color=MEAN, edgecolors="white",
                       linewidths=0.65, s=48, zorder=5)
        if extreme in rows:
            extreme_idx = rows.index(extreme)
            axes[0].annotate(f"{extreme['symbol']}  {extreme[CAR]:.2f}%",
                             (group[extreme_idx], idx + jitter[extreme_idx]),
                             xytext=(5, 10), textcoords="offset points", fontsize=9, color=MUTED)
    for ax, step in zip(axes, (10, 5), strict=True):
        car_axis(ax, step)
        ax.set_yticks(range(len(labels)))
        ax.set_ylim(len(labels) - 0.48, -0.48)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticklabels(labels)
    axes[1].tick_params(labelleft=False)
    axes[0].set_xlim(min(-10, 5 * np.floor(car.min() / 5)),
                     max(10, 5 * np.ceil(car.max() / 5)))
    axes[0].set_title("全距", loc="left", fontsize=11, pad=10)
    axes[1].set_xlim(-10, 10)
    axes[1].set_title("中央區間｜±10%", loc="left", fontsize=11, pad=10)
    fig.legend(handles=[
        Line2D([], [], marker="o", color=MUTED, linestyle="", label="單筆事件"),
        Line2D([], [], color=MUTED, alpha=0.4, linewidth=7, label="第 25 至 75 百分位"),
        Line2D([], [], marker="|", color=INK, linestyle="", markersize=12, label="中位數"),
        Line2D([], [], marker="D", color=MEAN, linestyle="", label="平均數"),
    ], loc="lower center", ncols=4, bbox_to_anchor=(0.5, 0.027), frameon=False)
    save(fig, filename)


def plot_timeline(events):
    fig, ax = plt.subplots(figsize=(12, 4.9))
    fig.subplots_adjust(left=0.09, right=0.96, top=0.76, bottom=0.21)
    heading(fig, "CAR 隨事件日的分布", "每個點代表一筆事件，日期為用來計算 CAR 的事件交易日")
    for event_type, color in zip(MODELED_EVENT_TYPES, GROUP_COLORS, strict=True):
        rows = [row for row in events if row["event_type"] == event_type]
        ax.scatter([date.fromisoformat(row["t0"]) for row in rows], values(rows),
                   color=color, alpha=0.75, s=25, edgecolors="white", linewidths=0.35,
                   label=event_type, zorder=3)
    unclassified = [row for row in events if row["event_type"] not in MODELED_EVENT_TYPES]
    if unclassified:
        ax.scatter([date.fromisoformat(row["t0"]) for row in unclassified], values(unclassified),
                   color=MUTED, s=25, label="其他或未分類", zorder=3)
    lowest = sorted(events, key=lambda row: row[CAR])[:3]
    for idx, row in enumerate(lowest):
        offset, alignment = (-10, "top") if idx != 2 else (8, "bottom")
        ax.annotate(f"{row['symbol']}  {row[CAR]:.2f}%", (date.fromisoformat(row["t0"]), row[CAR]),
                    xytext=(6 if idx == 2 else -6, offset), textcoords="offset points",
                    ha="left" if idx == 2 else "right", va=alignment,
                    color=MUTED, fontsize=9)
    car_axis(ax, 10, vertical=True)
    ax.set_xlabel("事件交易日")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.margins(x=0.04, y=0.19)
    fig.legend(loc="lower center", ncols=4, bbox_to_anchor=(0.5, 0.027), frameon=False)
    save(fig, "car-timeline.png")


def main(events=None):
    font_names = {font.name for font in font_manager.fontManager.ttflist}
    for family in ("Microsoft JhengHei", "Noto Sans CJK TC", "PingFang TC"):
        if family in font_names:
            plt.rcParams["font.family"] = [family, "DejaVu Sans"]
            break
    else:
        raise SystemExit("Install a Traditional Chinese font such as Noto Sans CJK TC to render the charts.")
    plt.rcParams.update({"text.color": INK, "axes.labelcolor": INK, "axes.titlecolor": INK})
    if events is None:
        events, _, _, _ = load_analyzed_events()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    plot_histogram(events)

    event_groups = [
        (event_type, [row for row in events if row["event_type"] == event_type], color)
        for event_type, color in zip(MODELED_EVENT_TYPES, GROUP_COLORS, strict=True)
    ]
    plot_groups(events, [group for group in event_groups if group[1]], "car-by-event-type.png",
                "依資安事件類型比較 CAR", "分組沿用 UMD 原始事件類型", left=0.18)

    filing_groups = [
        ("未找到指定 8-K", [row for row in events if row["confound_status"] == "no_tagged_8k_found"], POSITIVE),
        ("找到指定 8-K", [row for row in events if row["confound_status"] == "recorded_8k"], NEGATIVE),
    ]
    if all(rows for _, rows, _ in filing_groups):
        checked = [row for _, rows, _ in filing_groups for row in rows]
        plot_groups(checked, filing_groups, "car-by-8k.png", "依同期 SEC 申報查核結果比較 CAR",
                    "限完成查核的事件｜在三日事件窗內尋找含指定項目的 8-K 或 8-K/A", left=0.21)
    plot_timeline(events)


if __name__ == "__main__":
    OUTPUT = ROOT / "output/original"
    main()
