"""T6.4b：主要比較的差距與 95% CI → output/car_by_group_v4.png。

    python analysis/v4/plot_v4.py

只讀 output/summary_v4.json。顏色為 dataviz 參考調色盤前三個類別色（all-pairs 驗證通過）；
橘、青對白底對比低於 3:1，因此每個點都直接標示期間與數值。
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.transforms  # noqa: E402

V4 = Path(__file__).resolve().parent
OUT = V4 / "output"
TEXT, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
PERIODS = (("new", "新期間 2021–2024", "#257de0"), ("main", "main 期間 2025–2026", "#f47230"),
           ("pooled", "合併", "#00b894"))
RQS = (("RQ2a", "RQ2a 營運影響 − Exploitive"), ("RQ2b", "RQ2b 發行人核心停擺 − Exploitive"))
plt.rcParams.update({"font.family": ["Microsoft JhengHei", "sans-serif"], "axes.unicode_minus": False})


def main():
    s = json.loads((OUT / "summary_v4.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    col = matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData)
    y, ticks = 0.0, []
    for q, ql in RQS:
        ticks.append((y - 0.6, ql))
        for k, label, color in PERIODS:
            c = s["results"][k][q]
            lo, hi = c["welch_ci95_pp"]
            ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round", zorder=2)
            ax.plot(c["difference_pp"], y, "o", ms=8, color=color, mec="white", mew=2, zorder=3)
            ax.text(1.02, y, f"{label}  {c['difference_pp']:+.2f} [{lo:+.2f}, {hi:+.2f}]  n = {c['n_a']} 對 {c['n_b']}",
                    transform=col, va="center", fontsize=8.5, color=TEXT)
            y -= 0.6
        y -= 0.8
    ax.axvline(0, color=MUTED, lw=1, zorder=1)
    ax.set_yticks([t for t, _ in ticks], [lab for _, lab in ticks], fontsize=10, color=TEXT)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(y + 0.6, 0.8)
    ax.set_xlim(-7, 4)
    ax.set_xlabel("CAR[−1,+1] 差距（百分點），兩組皆排除財報重疊；線段為 Welch 95% CI", fontsize=9, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="x", colors=MUTED, labelsize=9)
    fig.suptitle("獨立的新期間沒有重現 main 的負向差距，合併後兩個區間都含 0", x=0.02, ha="left", fontsize=13,
                 color=TEXT)
    fig.subplots_adjust(left=0.24, right=0.62, top=0.88, bottom=0.12)
    fig.savefig(OUT / "car_by_group_v4.png", dpi=160)


if __name__ == "__main__":
    main()
