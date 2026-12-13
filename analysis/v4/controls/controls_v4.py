"""T7.7：新期間事件的同期 8-K 與財務控制變數（原 T3.2、T3.3）。

    python analysis/v4/controls/controls_v4.py → controls/controls_v4.csv

直接呼叫 main `prepare_controls.py` 的 `finance` 與 `filing_check`，不改 main 程式：
- finance：公開日前一交易日的 Yahoo 收盤價 × XBRL 流通股數（截止日前申報），得市值與 P/B 代理變數。
- filing_check：t0 前後一交易日 [t0−1, t0+1] 內，帶 Item 1.01／2.01／2.02／2.05／5.02 的 8-K。
交易日曆用 prices_v4.csv 的 SPY；快取改到 analysis/v4/.cache/sec/controls/（gitignored）；
SEC User-Agent 從 analysis/v4/.env 讀。價格代號沿用 fetch_prices 的 YAHOO_SYMBOL 對照。不計算任何報酬。
"""
import csv
import sys
from bisect import bisect_left
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
ROOT = V4.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(V4))
sys.path.insert(0, str(V4 / "sec"))
sys.path.insert(0, str(V4 / "prices"))
import prepare_controls as pc  # noqa: E402
from common import write_csv  # noqa: E402
from fetch_prices import YAHOO_SYMBOL  # noqa: E402
from sec_lib import agent  # noqa: E402

pc.CACHE = V4 / ".cache" / "sec" / "controls"


def detail(fin):
    """把 main 的 missing_or_nonpositive_disclosed_inputs 依 main events.csv 的細分類拆開（判斷順序：股數→權益）。"""
    s = fin["finance_status"]
    if s != "missing_or_nonpositive_disclosed_inputs":
        return s
    if not fin["finance_shares"] or float(fin["finance_shares"]) <= 0:
        return "shares_missing_or_nonpositive"
    if not fin["finance_equity"]:
        return "equity_not_available_in_usd"  # 多為 IFRS／20-F 申報者，或只以維度揭露
    return "equity_nonpositive"


def main():
    pc.CACHE.mkdir(parents=True, exist_ok=True)
    ua = agent()
    days = sorted(r["date"] for r in csv.DictReader((V4 / "prices" / "prices_v4.csv").open(encoding="utf-8-sig"))
                  if r["symbol"] == "SPY")
    index = {d: i for i, d in enumerate(days)}
    cik = {r["symbol"]: r["cik"] for r in csv.DictReader((V4 / "sec" / "cik_v4.csv").open(encoding="utf-8-sig"))}
    events = list(csv.DictReader((V4 / "prices" / "t0_v4.csv").open(encoding="utf-8-sig")))
    out = []
    for e in events:
        row = {"cik": cik.get(e["symbol"], ""), "announcement_date": e["announcement_date"],
               "symbol": YAHOO_SYMBOL.get(e["symbol"], e["symbol"])}
        i = bisect_left(days, e["announcement_date"])
        fin = pc.finance(row, days[i - 1], ua) if i else {**dict.fromkeys(pc.FIELDS, ""),
                                                         "finance_status": "previous_session_missing"}
        c = index[e["t0"]]
        conf = pc.filing_check(row, days[max(0, c - 1):c + 2], ua)
        out.append({"year": e["year"], "finance_status_detail": detail(fin), "slug": e["slug"], "symbol": e["symbol"], "price_symbol": row["symbol"],
                    "cik": row["cik"], "event_type": e["event_type"], "announcement_date": e["announcement_date"],
                    "t0": e["t0"], **fin, **conf})
    write_csv(HERE / "controls_v4.csv", out)
    print(len(out), "events")
    print("finance_status:", Counter(r["finance_status"] for r in out))
    print("finance_status_detail:", Counter(r["finance_status_detail"] for r in out))
    print("confound_status:", Counter(r["confound_status"] for r in out))


if __name__ == "__main__":
    main()
