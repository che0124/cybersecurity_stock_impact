"""T8.1 追加：main 代號的延伸行情（長事件窗用）→ prices/prices_main_ext.csv、prices/main_ext_check.md。

    python analysis/v4/prices/fetch_main_ext.py

用 fetch_prices.py 同一個 Yahoo 抓法（chart v8 adjclose），期間 2023-06-01～2026-12-12。main 的 data/prices.csv 不動。
驗證：與 main 重疊日期的日報酬一致（容許差 1e-5）才標記為 validated。
"""
import csv
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
ROOT = V4.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(V4))
import fetch_prices as fp  # noqa: E402
from common import write_csv  # noqa: E402

fp.START, fp.END = date(2023, 6, 1), date(2026, 12, 12)
TOL = 1e-5


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def rets(px):
    """日報酬，鍵為 (前一日, 當日)；只有兩邊前一日相同時才比對（main 行情可能有不相連的多段）。"""
    d = sorted(px)
    return {(d[i - 1], d[i]): px[d[i]] / px[d[i - 1]] - 1 for i in range(1, len(d))}


def main():
    main_px = {}
    for r in read(ROOT / "data" / "prices.csv"):
        main_px.setdefault(r["symbol"], {})[r["date"]] = float(r["adjusted_close"])
    symbols = sorted(s for s in main_px if s not in fp.NON_YAHOO_IN_MAIN)
    rows, lines = [], ["# main 延伸行情驗證（T8.1）", "",
                       f"期間 {fp.START}～{fp.END}；與 data/prices.csv 重疊日期的日報酬最大差須 < {TOL:g}。", "",
                       "| 代號 | 重疊報酬日數 | 最大差 | 結果 |", "|---|---|---|---|"]
    ok = bad = 0
    for s in symbols:
        try:
            px = fp.fetch(s)
        except Exception as e:  # noqa: BLE001
            lines.append(f"| {s} | — | — | 抓取失敗：{type(e).__name__} |")
            bad += 1
            continue
        a, b = rets(px), rets(main_px[s])
        common = [k for k in a if k in b]
        diff = max((abs(a[d] - b[d]) for d in common), default=float("inf"))
        status = "validated" if common and diff < TOL else "mismatch"
        ok += status == "validated"
        bad += status != "validated"
        if status != "validated":
            lines.append(f"| {s} | {len(common)} | {diff:.2e} | 不一致，沿用 main 行情 |")
        rows += [{"symbol": s, "date": d, "adjusted_close": v, "status": status} for d, v in sorted(px.items())]
    lines.insert(4, f"抓取 {len(symbols)} 個代號：通過 {ok}、未通過 {bad}（未通過者列於下表；通過者不逐一列出）。\n")
    write_csv(HERE / "prices_main_ext.csv", rows)
    (HERE / "main_ext_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
