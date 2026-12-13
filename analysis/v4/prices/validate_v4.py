"""T6.3c：新期間行情驗證 → prices/validation_v4.md。

    python analysis/v4/prices/validate_v4.py

1. prices_v4 與 main data/prices.csv 重疊期間的 SPY 日報酬一致。
2. 以獨立實作的市場模型（不呼叫 analyze.market_car）重算新期間 CAR，與 events_car_v4.csv 比較。
3. 估計窗與事件窗中單日報酬絕對值 > 50% 的紀錄。
4. 改用新代號的證券是否涵蓋事件窗。
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
ROOT = V4.parents[1]
RENAMED = {"GCI": "TDAY", "HLX": "HOS", "COMM": "VISN", "DOOO": "DOO", "ABB": "ABBNY"}
TOL_SPY, TOL_CAR, JUMP = 1e-6, 1e-6, 0.5


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def series(rows):
    out = {}
    for r in rows:
        out.setdefault(r["symbol"], {})[r["date"]] = float(r["adjusted_close"])
    return out


def returns(px):
    d = sorted(px)
    return {d[i]: px[d[i]] / px[d[i - 1]] - 1 for i in range(1, len(d))}


def independent_car(stock, spy, days, t0):
    """以 SPY 交易日曆：估計窗為 t0 前第 250 到第 31 個交易日、CAR 窗 [−1, +1]；兩邊相鄰交易日都有價才算一對。"""
    i = days.index(t0)
    est, win = [], []
    for k in range(max(1, i - 250), i + 2):
        prev, cur = days[k - 1], days[k]
        if prev in stock and cur in stock:
            pair = (stock[cur] / stock[prev] - 1, spy[cur] / spy[prev] - 1)
            if k - i <= -31:
                est.append(pair)
            elif -1 <= k - i <= 1:
                win.append(pair)
    if len(est) < 120 or len(win) < 3:
        return None, len(est)
    e = np.array(est)
    beta = np.cov(e[:, 0], e[:, 1], ddof=1)[0, 1] / np.var(e[:, 1], ddof=1)
    alpha = e[:, 0].mean() - beta * e[:, 1].mean()
    return 100 * sum(s - alpha - beta * mk for s, mk in win), len(est)


def main():
    v4 = series(read(HERE / "prices_v4.csv"))
    main_px = series([r for r in read(ROOT / "data" / "prices.csv") if r["symbol"] == "SPY"])
    lines = ["# T6.3c 新期間行情驗證", ""]

    # 1. SPY
    r4, rm = returns(v4["SPY"]), returns(main_px["SPY"])
    common = sorted(set(r4) & set(rm))
    diff = max(abs(r4[d] - rm[d]) for d in common)
    lines += ["## 1. SPY 日報酬一致性", "",
              f"重疊 {len(common)} 個交易日（{common[0]}～{common[-1]}），最大差 {diff:.2e}；"
              f"{'通過' if diff < TOL_SPY else '未通過'}（容許 {TOL_SPY:g}）。", ""]

    # 2. 獨立重算 CAR
    days = sorted(v4["SPY"])
    ev = [e for e in read(V4 / "output" / "events_car_v4.csv") if e["period"] == "new" and e["car_pp"]]
    bad = []
    worst = 0.0
    for e in ev:
        car, n = independent_car(v4[e["symbol"]], v4["SPY"], days, e["t0"])
        d = abs(car - float(e["car_pp"])) if car is not None else float("inf")
        worst = max(worst, d)
        if d > TOL_CAR or n != int(e["estimation_n"]):
            bad.append((e["symbol"], e["t0"], e["car_pp"], car, n, e["estimation_n"]))
    lines += ["## 2. 獨立實作重算新期間 CAR", "",
              f"{len(ev)} 筆，最大差 {worst:.2e} 個百分點；不一致 {len(bad)} 筆（容許 {TOL_CAR:g}，估計天數也須相同）。", ""]
    lines += [f"- {b}" for b in bad]

    # 3. 單日大幅變動
    lines += ["", f"## 3. 估計窗與事件窗中單日報酬絕對值 > {JUMP:.0%}", "",
              "| 代號 | t0 | 日期 | 相對 t0 | 日報酬 | 組別 | CAR |", "|---|---|---|---|---|---|---|"]
    hits = 0
    for e in ev:
        px, i = v4[e["symbol"]], days.index(e["t0"])
        for k in range(max(1, i - 250), i + 2):
            prev, cur = days[k - 1], days[k]
            if prev in px and cur in px and abs(px[cur] / px[prev] - 1) > JUMP:
                hits += 1
                lines.append(f"| {e['symbol']} | {e['t0']} | {cur} | {k - i} | {px[cur] / px[prev] - 1:+.1%} | "
                             f"{e['event_type']} | {float(e['car_pp']):+.2f} |")
    if not hits:
        lines.append("| （無） | | | | | | |")
    lines += ["", "人工判讀（2026-12-13）：5 筆都是真實的股價變動，不是分割或代號錯配；都落在估計窗，不在事件窗 [−1, +1]。"
              "比照 main，不另做處理。",
              "- TLS 2022-11-09：第三季財報下修全年財測，單日跌約 69%（TipRanks、GuruFocus 報導）。",
              "- GL 2024-04-11：Fuzzy Panda 放空報告，收盤跌 53%（CNBC、Bloomberg 報導）。",
              "- VEON 2022-03-04：俄烏戰爭後暴跌再反彈（3 月初償還 4.17 億美元債券後連日大漲）；當日成交量 1,229 萬，前一日 475 萬；"
              "Yahoo 分割紀錄只有 2023-03-08 的 1:25 ADS 比率變更。",
              "- VKTX 2022-12-19、2023-03-28：當日成交量 9,645 萬、6,273 萬（平日約 70 萬至 190 萬），2023-03 為減重藥 VK2735 臨床資料"
              "（Motley Fool 報導）；Yahoo 無分割紀錄。"]

    # 4. 改用新代號
    lines += ["", "## 4. 改用新代號的證券", "", "| 原代號 | Yahoo 代號 | t0 | 行情起訖 | 事件窗 [−1,+1] 有價 | 估計天數 |",
              "|---|---|---|---|---|---|"]
    for e in ev:
        if e["symbol"] in RENAMED:
            px, i = v4[e["symbol"]], days.index(e["t0"])
            ok = all(days[k] in px for k in (i - 2, i - 1, i, i + 1))
            lines.append(f"| {e['symbol']} | {RENAMED[e['symbol']]} | {e['t0']} | {min(px)}～{max(px)} | "
                         f"{'是' if ok else '否'} | {e['estimation_n']} |")
    (HERE / "validation_v4.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
