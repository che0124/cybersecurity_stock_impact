"""v3 圖表（只讀 output/events_v3.csv 與 inputs/opimpact_8k_items.csv）。

    python analysis/v3/plot_v3.py
輸出：output/car_by_group.png、output/opimpact_events.png
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
INK, MUTED, GRID = "#191919", "#666666", "#e5e5e5"
C_EXP, C_OP, C_CORE = "#a3a3a3", "#f47230", "#257de0"
plt.rcParams.update({"font.family": ["Microsoft JhengHei", "sans-serif"], "axes.unicode_minus": False,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.edgecolor": MUTED})


def load():
    with (OUT / "events_v3.csv").open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    with (HERE / "inputs" / "opimpact_8k_items.csv").open(encoding="utf-8", newline="") as fh:
        earn = {r["source_slug"] for r in csv.DictReader(fh) if r["earnings_202"] == "1"}
    for r in rows:
        r["car"] = float(r["car_pp"])
        r["earn"] = r["source_slug"] in earn
        r["core_issuer"] = r["opimpact"] == "1" and r["core_halt"] == "Y" and r["entity_level"] == "issuer"
    return rows


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def car_by_group(rows):
    groups = [("Exploitive", [r for r in rows if r["event_type"] == "Exploitive"], C_EXP),
              ("營運影響：子公司或\n未確認核心停擺", [r for r in rows if r["opimpact"] == "1" and not r["core_issuer"]], C_OP),
              ("營運影響：發行人本身\n且核心停擺", [r for r in rows if r["core_issuer"]], C_CORE)]
    rng = np.random.default_rng(3)
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    style(ax)
    ax.axhline(0, color=MUTED, linewidth=0.9)
    for i, (label, sub, color) in enumerate(groups):
        y = np.array([r["car"] for r in sub])
        x = i + rng.uniform(-0.2, 0.2, len(y))
        e = np.array([r["earn"] for r in sub])
        ax.scatter(x[~e], y[~e], s=26 if i == 0 else 40, color=color, alpha=0.75, edgecolor="white", linewidth=0.5, zorder=3)
        if e.any():
            ax.scatter(x[e], y[e], s=52, facecolor="none", edgecolor=color, linewidth=1.8, zorder=4)
        ax.hlines(np.median(y), i - 0.3, i + 0.3, color=INK, linewidth=1.6, zorder=5)
        ax.scatter([i + 0.37], [y.mean()], marker="D", s=34, color=INK, zorder=5)
        clean = y[~e]
        second = "（財報未逐筆查證）" if i == 0 else f"排除財報重疊：平均 {clean.mean():+.2f}"
        ax.text(i, 0.02, f"N = {len(y)}，平均 {y.mean():+.2f}\n{second}",
                transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=9, color=MUTED)
    ax.set_xticks(range(3), [g[0] for g in groups])
    ax.set_xlim(-0.6, 2.6)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo - (hi - lo) * 0.16, hi)
    ax.set_ylabel("CAR[-1,+1]（百分點）")
    handles = [Line2D([], [], color=INK, linewidth=1.6, label="中位數"),
               Line2D([], [], marker="D", linestyle="", color=INK, markersize=6, label="平均"),
               Line2D([], [], marker="o", linestyle="", markerfacecolor="none", markeredgecolor=MUTED,
                      markeredgewidth=1.8, markersize=7, label="窗口內有 Item 2.02 財報（僅營運影響組經查證）")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle("核心營運停擺的事件跌得較多，但其中最大的跌幅多半撞上財報", x=0.07, ha="left", fontsize=13)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    fig.savefig(OUT / "car_by_group.png", dpi=160)
    plt.close(fig)


def opimpact_events(rows):
    op = sorted([r for r in rows if r["opimpact"] == "1"], key=lambda r: r["car"])
    fig, ax = plt.subplots(figsize=(9, 8))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ys = np.arange(len(op))
    colors = [C_CORE if r["core_issuer"] else C_OP for r in op]
    ax.barh(ys, [r["car"] for r in op], color=colors, height=0.7,
            hatch=None, edgecolor=[INK if r["earn"] else "none" for r in op], linewidth=1.2)
    ax.axvline(0, color=MUTED, linewidth=0.9)
    ax.set_yticks(ys, [f"{r['symbol']}（{r['event_type'][0]}）" + ("  ★財報" if r["earn"] else "") for r in op], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("CAR[-1,+1]（百分點）")
    handles = [plt.Rectangle((0, 0), 1, 1, color=C_CORE, label="發行人本身且核心停擺"),
               plt.Rectangle((0, 0), 1, 1, color=C_OP, label="其他營運影響事件"),
               plt.Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=INK, label="★ 窗口內有 Item 2.02 財報")]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=9)
    ax.set_title("營運影響事件逐筆（D = Disruptive，M = Mixed）", loc="left", fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "opimpact_events.png", dpi=160)
    plt.close(fig)


def main():
    rows = load()
    car_by_group(rows)
    opimpact_events(rows)
    print("wrote output/car_by_group.png, output/opimpact_events.png")


if __name__ == "__main__":
    main()
