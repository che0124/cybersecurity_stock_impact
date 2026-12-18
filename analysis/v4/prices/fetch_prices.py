"""T3.1：抓行情、驗證抓法、計算 t0（不計算新事件的 CAR）。

    python analysis/v4/prices/fetch_prices.py

輸出（本資料夾）：
- prices_v4.csv      symbol,date,adjusted_close（Yahoo chart v8 的 adjclose，與 main 的 data/prices.csv 同格式）
- t0_v4.csv          year,slug,symbol,event_type,announcement_date,first_time_et,t0,t0_rule,price_coverage
                     （T7.5：events_v4_2021～2024 中 t0 ≥ 2021-04-16 的事件；t0_v4_2024.csv 為 T3.1 試點紀錄，不再產生）
- validation.md      用同一套抓法重算 main 數筆事件的 CAR，與 main 價格算出的結果比較

原始回應存在 analysis/v4/.cache/yahoo/（gitignored）。只對事件清單中的代號與 SPY 發出請求。
"""
import csv
import json
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
ROOT = V4.parent.parent
sys.path.insert(0, str(V4))
sys.path.insert(0, str(ROOT))
from common import CACHE, write_csv  # noqa: E402
from analyze import DATA, INCLUDED_CAR_SAMPLE, market_car, read_csv  # noqa: E402

START, END = date(2020, 4, 1), date(2026, 1, 1)  # A4：t0 = 2021-04-16 的估計窗起點約為 2020-04-17
YEARS = (2021, 2022, 2023, 2024)
T0_MIN = "2021-04-16"  # A4 新期間
AD_MIN = "2021-04-10"  # 公開日略早於 T0_MIN 者仍可能因非交易日／盤後順延進入新期間
# 我們的代號 → Yahoo 代號。IGT 於 2025 年更名 Brightstar Lottery（同一檔 NYSE 證券），代號改為 BRSL。
YAHOO_SYMBOL = {"UHAL.B": "UHAL-B", "IGT": "BRSL",
                # T7.5：公司改名、同一檔證券換代號（Yahoo 搜尋確認；firstTradeDate 與原上市日相符）
                "GCI": "TDAY",    # Gannett → USA TODAY Co.
                "HLX": "HOS",     # Helix Energy Solutions → Hornbeck Offshore Services（同一 CIK 866829）
                "COMM": "VISN",   # CommScope → Vistance Networks
                "DOOO": "DOO",    # BRP Inc. 美國代號
                "ABB": "ABBNY"}   # ABB ADS 2023 年自 NYSE 下市後於 OTC 以 ABBNY 交易，同一檔 ADS
# Yahoo 已把代號重新分配給新證券（firstTradeDate 2026-07）的情況，比照 main 改用 Stock Analysis。
# EA：與 main data/prices.csv 的 254 個重疊交易日相比，日報酬差異 0。
STOCKANALYSIS = {"EA"}
# main README：這些代號的行情不是來自 Yahoo，不拿來驗證抓法
NON_YAHOO_IN_MAIN = {"EA", "FARM", "MASI", "SEM", "SRDX", "WBD", "WOW", "SKYD", "BTM"}
N_VALIDATE = 8
TOLERANCE_PP = 0.01
VALIDATE_T0 = ("2024-08-01", "2025-11-30")


def stamp(d):
    return int(datetime.combine(d, datetime.min.time(), timezone.utc).timestamp())


def fetch_stockanalysis(symbol):
    path = CACHE / "stockanalysis" / f"{symbol}_5Y.json"
    if not path.exists():
        url = f"https://api.stockanalysis.com/api/symbol/s/{quote(symbol, safe='')}/history?range=5Y"
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            body = r.read()
        json.loads(body)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    doc = json.loads(path.read_bytes())
    if doc.get("status") != 200:
        raise ValueError(f"{symbol}: stockanalysis {doc.get('message')}")
    return {r["t"]: r["a"] for r in doc["data"]
            if r.get("a") and r["a"] > 0 and START.isoformat() <= r["t"] < END.isoformat()}


def fetch(symbol):
    if symbol in STOCKANALYSIS:
        return fetch_stockanalysis(symbol)
    ysym = YAHOO_SYMBOL.get(symbol, symbol)
    path = CACHE / "yahoo" / f"{ysym}_{START}_{END}.json"
    if not path.exists():
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(ysym, safe='')}"
               f"?period1={stamp(START)}&period2={stamp(END)}&interval=1d&events=div%2Csplit")
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            body = r.read()
        json.loads(body)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        time.sleep(0.5)
    chart = json.loads(path.read_bytes())["chart"]
    if chart.get("error") or not chart.get("result"):
        raise ValueError(f"{symbol}: {chart.get('error')}")
    res = chart["result"][0]
    meta = res["meta"]
    if meta.get("currency") != "USD":
        raise ValueError(f"{symbol}: currency {meta.get('currency')}")
    adj = res["indicators"]["adjclose"][0]["adjclose"]
    out = {}
    for ts, v in zip(res.get("timestamp", []), adj, strict=True):
        if v is not None and v > 0:
            # Yahoo 時間戳為美東開盤時間（UTC 13:30/14:30），取 UTC 日期即交易日
            out[datetime.fromtimestamp(ts, timezone.utc).date().isoformat()] = v
    return out


def next_trading_day(day, days, strictly_after=False):
    for d in days:
        if d > day or (d == day and not strictly_after):
            return d
    raise ValueError(f"no trading day after {day}")


def compute_t0(row, days):
    ad, tm = row["announcement_date"], row["first_time_et"]
    after_close = bool(tm) and tm >= "16:00"
    t0 = next_trading_day(ad, days, strictly_after=after_close)
    if t0 == ad:
        rule = "same_day"
    elif after_close and ad in days:
        rule = "after_close_next"
    else:
        rule = "non_trading_next"
    return t0, rule


def validate(fetched):
    """用我們抓的行情重算 main 數筆事件的 CAR，與用 main data/prices.csv 算的比較。"""
    main_prices = {(r["symbol"], r["date"]): float(r["adjusted_close"]) for r in read_csv(DATA / "prices.csv")}
    main_days = sorted(d for s, d in main_prices if s == "SPY")
    events = [r for r in read_csv(DATA / "raw/events.csv")
              if r["analysis_status"] == INCLUDED_CAR_SAMPLE and r["symbol"] not in NON_YAHOO_IN_MAIN
              # main 價格自 2023-07-10 起、本抓法至 2025 年底：只取兩邊估計窗都完整的事件
              and VALIDATE_T0[0] <= r["t0"] <= VALIDATE_T0[1]]
    events = sorted(events, key=lambda r: r["source_slug"])[:N_VALIDATE]
    rows = []
    for e in events:
        sym, t0 = e["symbol"], e["t0"]
        mine = {("SPY", d): v for d, v in fetched["SPY"].items()}
        mine.update({(sym, d): v for d, v in fetch(sym).items()})
        my_days = sorted(d for s, d in mine if s == "SPY")
        n_main, car_main = market_car(sym, t0, main_prices, main_days, {d: i for i, d in enumerate(main_days)})
        n_mine, car_mine = market_car(sym, t0, mine, my_days, {d: i for i, d in enumerate(my_days)})
        rows.append((e["source_slug"], sym, t0, n_main, car_main, n_mine, car_mine))
    return rows


def main():
    fetched, failed = {"SPY": fetch("SPY")}, {}
    days = sorted(fetched["SPY"])
    events = [{**r, "year": y} for y in YEARS
              for r in csv.DictReader((V4 / f"events_v4_{y}.csv").open(encoding="utf-8-sig"))
              if r["announcement_date"] >= AD_MIN]
    events = [e for e in events if compute_t0(e, days)[0] >= T0_MIN]  # 只抓新期間事件的代號
    symbols = sorted({e["symbol"] for e in events})
    for s in symbols:
        try:
            fetched[s] = fetch(s)
        except (OSError, ValueError, KeyError, IndexError) as err:
            failed[s] = f"{type(err).__name__}: {err}"[:160]
    days = sorted(fetched["SPY"])
    write_csv(HERE / "prices_v4.csv",
              [{"symbol": s, "date": d, "adjusted_close": v}
               for s in sorted(fetched) for d, v in sorted(fetched[s].items())])

    t0_rows = []
    for e in events:
        t0, rule = compute_t0(e, days)
        if t0 < T0_MIN:
            continue
        series = fetched.get(e["symbol"], {})
        idx = days.index(t0)
        est = [d for d in days[max(0, idx - 250):idx - 30]]
        n_est = sum(1 for d in est if d in series)
        window_ok = all(days[idx + k] in series for k in (-1, 0, 1)) if idx + 1 < len(days) else False
        cov = ("no_prices" if not series else
               "ok" if window_ok and n_est >= 120 else
               f"short_estimation_{n_est}" if window_ok else "car_window_missing")
        t0_rows.append({"year": e["year"], "slug": e["slug"], "symbol": e["symbol"], "event_type": e["event_type"],
                        "announcement_date": e["announcement_date"], "first_time_et": e["first_time_et"],
                        "t0": t0, "t0_rule": rule, "price_coverage": cov})
    write_csv(HERE / "t0_v4.csv", t0_rows)

    val = validate(fetched)
    lines = ["# T3.1 行情抓法驗證", "",
             f"用 `fetch_prices.py` 的抓法（Yahoo chart v8 adjclose，{START}–{END}）重算 main 前 {N_VALIDATE} 筆"
             "（依 source_slug 排序、排除 main 非 Yahoo 來源的代號）已納入事件的 CAR[-1,+1]，"
             f"與 main `data/prices.csv` 算出的結果比較；容許差 {TOLERANCE_PP} 個百分點。", "",
             "| slug | 代號 | t0 | main 估計天數 | main CAR | 本抓法估計天數 | 本抓法 CAR | 差 |", "|---|---|---|---|---|---|---|---|"]
    ok = 0
    for slug, sym, t0, n1, c1, n2, c2 in val:
        diff = c2 - c1
        ok += abs(diff) <= TOLERANCE_PP
        lines.append(f"| {slug} | {sym} | {t0} | {n1} | {c1:.4f} | {n2} | {c2:.4f} | {diff:+.4f} |")
    lines += ["", f"通過 {ok}/{len(val)}。", ""]
    if failed:
        lines += ["## 抓取失敗", ""] + [f"- {s}：{m}" for s, m in failed.items()] + [""]
    (HERE / "validation.md").write_text("\n".join(lines), encoding="utf-8")

    from collections import Counter
    print(f"symbols {len(symbols)}, fetched {len(fetched) - 1}, failed {failed}")
    print("t0_rule:", Counter(r["t0_rule"] for r in t0_rows))
    print("coverage:", Counter(r["price_coverage"] for r in t0_rows))
    print(f"validation pass {ok}/{len(val)}")


if __name__ == "__main__":
    main()
