"""T7.8：補財務控制缺值（規則寫在 docs/tasks_v4.md T7.8a，在看結果前寫定）。

    python analysis/v4/controls/controls_supp_v4.py → controls/controls_supp_v4.csv

main 欄位（controls_v4.csv）不動。本檔對 main 未能估計的事件依 A–D 類補值，並產生合併欄：
ln_market_cap_final、pb_final、finance_final_source（main／supp_A…D）。
所有財務資料的期末日與申報日都早於公開日（同 main cutoff）；收盤價沿用 main：Yahoo 未還原 close、公開日前一交易日。
不計算任何報酬。
"""
import csv
import re
import sys
from bisect import bisect_left
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from math import log
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
ROOT = V4.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(V4))
sys.path.insert(0, str(V4 / "sec"))
import prepare_controls as pc  # noqa: E402
import sec_lib  # noqa: E402
from common import write_csv  # noqa: E402

pc.CACHE = V4 / ".cache" / "sec" / "controls"

# 每 ADS 代表的普通股數（逐家由事件前最近一份 20-F／40-F 原文查證）。普通股直接上市者為 1。
# 值：(比率, 依據)；VEON 依事件日分段（2023-03 起 1 ADS = 25 股）。
ADS_RATIO = {
    # T7.9 main 樣本（依事件前最近一份 20-F／40-F 封面）
    "TU": (1, "40-F 2026-02-12 封面: Common Shares listed on NYSE"),
    "TRI": (1, "40-F 2026-03-05 封面: Common Shares listed on Nasdaq"),
    "PHG": (1, "20-F 2026-02-19 封面: Common Shares listed on NYSE"),
    "ALC": (1, "20-F 2026-02-24 封面: Ordinary Shares listed on NYSE"),
    "EC": (20, "20-F 2026-04-30 封面: ADSs each representing 20 common shares"),
    "NYAX": (1, "20-F 2026-03-09 封面: Ordinary shares listed"),
    "NVO": (1, "20-F 2026-02-04 封面: American Depositary Receipts, each representing one B Share"),
    "ERIC": (1, "20-F 2025-03-11 封面: American Depositary Shares (each representing one B share)"),
    "RELX": (1, "20-F 2026-02-19 封面: ADSs each representing one RELX PLC ordinary share"),
    "STLA": (1, "20-F 2025-02-27 封面: Common Shares listed on NYSE"),
    "BRSL": (1, "20-F 2025-02-25 封面: Ordinary Shares listed"),
    "KT": (0.5, "20-F 2025-04-29 封面: ADSs each representing one-half of one share"),
    "BRAG": (1, "40-F 2025-03-31 封面: Common Shares listed"),
    "SKM": (5 / 9, "20-F 2024-04-29 封面: ADSs each representing five-ninths of one share"),
    "MUFG": (1, "20-F 2024-07-30: ADSs, each representing one share of common stock"),
    "CHKP": (1, "20-F 2022-04-14 封面: Ordinary shares listed on NASDAQ（F 類）"),
    "TM": (10, "20-F 2023-06-30 封面: Each American Depositary Share representing ten shares（F 類）"),
    "CHT": (10, "20-F 2023-04-17: one ADS represents 10 common stocks"),
    "DB": (1, "20-F 封面: Ordinary shares listed on NYSE"),
    "E": (2, "20-F 封面: ADSs represent the right to receive two Shares"),
    "EVO": (0.5, "20-F 2022-04-26: ADSs each representing one-half of one ordinary share"),
    "GLOB": (1, "20-F 封面: Common shares listed on NYSE"),
    "IHG": (1, "20-F 2022-03-03: Each ADS represents one ordinary share"),
    "INFY": (1, "20-F 2023-06-15: Each ADS currently represents one equity share"),
    "NOK": (1, "20-F 2024-02-29: ADSs, each representing one of our shares"),
    "PSO": (1, "20-F 2023-03-31: Each ADS represents one ordinary share"),
    "RACE": (1, "20-F 封面: Ordinary Shares listed on NYSE"),
    "RIO": (1, "20-F 2023-02-24: Each ADS represents one Rio Tinto plc ordinary share"),
    "SAN": (1, "20-F 2024-02-21: each ADS representing one share"),
    "SBSW": (4, "20-F 2024-04-26: Each ADS represents four ordinary shares"),
    "SHEL": (2, "20-F 2023-03-09: Each ADS represents two ordinary shares"),
    "SONY": (1, "20-F 2023-06-20: Each ADS represents one share of Common Stock"),
    "SPOT": (1, "Spotify 普通股直接於 NYSE 上市（20-F 純文字未擷取到封面表）"),
    "UBS": (1, "20-F 封面: Ordinary Shares listed on NYSE"),
    "VOD": (10, "20-F 2021-06-23: ADSs, each representing 10 ordinary shares"),
    "OMAB": (8, "20-F 2024-04-29: ADSs each representing 8 Series B shares"),
    "CLBT": (1, "20-F 封面: Ordinary shares listed on Nasdaq"),
    "DOOO": (1, "40-F 封面: Subordinate Voting Shares listed on Nasdaq"),
    "RCI": (1, "40-F 封面: Class B Non-Voting listed on NYSE"),
    "SLF": (1, "40-F 封面: Common Shares listed on NYSE"),
}
VEON_RATIO = [("2023-03-01", 25, "20-F 2023-07-24: ADSs, each representing 25 common shares"),
              ("0000-00-00", 1, "20-F 2022-04-29: ADSs, each representing one common share")]
# 股權結構無法以固定比率換算
UNRESOLVED = {"KOF": "units（3 Series B + 5 Series L）與 Series A 並存，ADS = 10 units；股數無法以單一比率換算"}
FOREIGN_FORMS = ("20-F", "40-F", "20-F/A", "40-F/A")
COVER = re.compile(r'<ix:nonFraction\b([^>]*name="dei:EntityCommonStockSharesOutstanding"[^>]*)>(.*?)</ix:nonFraction>',
                   re.I | re.S)


def attr(s, k):
    m = re.search(rf'\b{k}="([^"]*)"', s)
    return m.group(1) if m else ""


def cover_shares(cik, cutoff, forms, weight=None):
    """公開日前最近一份指定表單的 inline XBRL 封面：各股類 EntityCommonStockSharesOutstanding 合計。"""
    subs = [r for r in sec_lib.submissions(cik)[1] if r["form"] in forms and r["filingDate"] < cutoff]
    for r in sorted(subs, key=lambda r: r["filingDate"], reverse=True)[:3]:
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{r['accessionNumber'].replace('-', '')}/{r['primaryDocument']}"
        try:
            raw = sec_lib.get(url, binary=True).decode("utf-8", "ignore")
        except OSError:
            continue
        seen, total = {}, 0.0
        for a, body in COVER.findall(raw):
            v = re.sub(r"<[^>]+>|[,\s]", "", body)
            if not v or not re.fullmatch(r"[\d.]+", v):
                continue
            val = float(v) * 10 ** int(attr(a, "scale") or 0)
            ctx = attr(a, "contextRef")
            m = re.search(r'<xbrli:context id="%s">(.*?)</xbrli:context>' % re.escape(ctx), raw, re.S)
            if m and re.search(r"Prefer", m.group(1), re.I):
                continue  # 封面也列優先股（如 SLF 40-F），只計普通股
            if weight and m and re.search(weight[0], m.group(1)):
                val *= weight[1]  # 經濟權利不同的股類換算成上市股類（BRK：1 A = 1500 B）
            seen[ctx] = val  # 同一 context 重複出現只算一次
        total = sum(seen.values())
        if total > 0:
            return total, len(seen), r["form"], r["filingDate"], url
    return None


def latest_fact(doc, cands, cutoff):
    """依候選順序取第一個有資料的 (namespace, tag)，期末日最新者（同期末偏好 USD）。"""
    for ns, tag in cands:
        units = doc.get("facts", {}).get(ns, {}).get(tag, {}).get("units", {})
        best = None
        for unit, rows in units.items():
            for x in rows:
                if (x.get("end") and x.get("filed") and x["end"] < cutoff and x["filed"] < cutoff
                        and "start" not in x and isinstance(x.get("val"), (int, float))):
                    key = (x["end"], unit == "USD", x["filed"])
                    if best is None or key > best[0]:
                        best = (key, unit, x)
        if best:
            return ns, tag, best[1], best[2]
    return None


def close_usd(symbol, previous):
    """與 main finance 相同的 Yahoo 收盤價抓法（同一 URL 與快取鍵）。"""
    start = int(datetime.combine(date.fromisoformat(previous), datetime.min.time(), timezone.utc).timestamp())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe='')}"
           f"?period1={start}&period2={start + 86400}&interval=1d")
    chart = pc.fetch(url, f"close_{symbol}_{previous}", "Mozilla/5.0")["chart"]["result"][0]
    if chart["meta"]["currency"] != "USD" or chart["meta"]["symbol"] != symbol:
        raise ValueError("unexpected_price_currency_or_symbol")
    px = {datetime.fromtimestamp(t, timezone.utc).date().isoformat(): v
          for t, v in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"], strict=True)}
    if not px.get(previous):
        raise ValueError("previous_close_missing")
    return px[previous], url


def fx_usd(cur, previous):
    """1 單位外幣 = ? 美元：Yahoo <cur>USD=X，取當地日期 ≤ 公開日前一交易日的最後一筆收盤。"""
    if cur == "USD":
        return 1.0, ""
    d = date.fromisoformat(previous)
    p1 = int(datetime.combine(d - timedelta(days=6), datetime.min.time(), timezone.utc).timestamp())
    p2 = int(datetime.combine(d + timedelta(days=1), datetime.min.time(), timezone.utc).timestamp())
    sym = f"{cur}USD=X"
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(sym, safe='')}?period1={p1}&period2={p2}&interval=1d"
    chart = pc.fetch(url, f"fx_{cur}_{previous}", "Mozilla/5.0")["chart"]["result"][0]
    off = chart["meta"].get("gmtoffset", 0)
    bars = [(datetime.fromtimestamp(t + off, timezone.utc).date().isoformat(), v)
            for t, v in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"], strict=True) if v]
    bars = [b for b in bars if b[0] <= previous]
    if not bars:
        raise ValueError("fx_missing")
    return bars[-1][1], url


def split_factor(symbol, previous):
    """Yahoo chart 的 close 已回溯調整分割（含 Yahoo 視為分割的分拆）：回傳公開日前一交易日之後到抓取日為止所有分割因子的乘積，
    收盤價 × 因子 = 當時的原始收盤價。T7.8 對 main 邏輯的修正（main 欄位不動，只用於 final 欄）。"""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe='')}?range=max&interval=1mo&events=split"
    res = pc.fetch(url, f"splits_{symbol}", "Mozilla/5.0")["chart"]["result"][0]
    f = 1.0
    for v in res.get("events", {}).get("splits", {}).values():
        # Windows 的 fromtimestamp 不接受 1970 前的負值（早年分割），改用 epoch + timedelta
        if (datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=v["date"])).date().isoformat() > previous:
            f *= v["numerator"] / v["denominator"]
    return f


STALE_DAYS = 400  # 股數期末日早於公開日超過此天數視為過舊，改用封面股數
CLASS_WEIGHT = {"BRK-B": (r"CommonClassAMember", 1500)}
COVER_ONLY = {"RIO": "雙重上市公司（plc + Ltd），companyfacts 只有 plc 股數；改用封面所有股類合計"}


def supplement(r, previous, ua):
    out = dict(supp_class="", supp_shares="", supp_shares_source="", supp_close="", supp_ads_ratio="",
               supp_equity_usd="", supp_equity_source="", supp_fx="", supp_ln_market_cap="", supp_pb="",
               supp_status="", supp_note="")
    det, cik, cutoff = r["finance_status_detail"], r["cik"], r["announcement_date"]
    age = lambda d: (date.fromisoformat(cutoff) - date.fromisoformat(d)).days if d else 0  # noqa: E731
    refresh = det == "estimated_proxy"
    if refresh and age(r["finance_shares_asof"]) <= STALE_DAYS and age(r["finance_equity_asof"]) <= STALE_DAYS \
            and r["symbol"] not in COVER_ONLY:
        return out
    if det.startswith("source_unavailable") or not cik:
        return {**out, "supp_class": "E", "supp_status": "not_handled_no_price_or_sec"}
    sym = r["symbol"]
    if sym in UNRESOLVED:
        return {**out, "supp_class": "D", "supp_status": "unresolved", "supp_note": UNRESOLVED[sym]}
    subs = sec_lib.submissions(cik)[1]
    annual = [x["form"] for x in sorted(subs, key=lambda x: x["filingDate"])
              if x["form"] in ("10-K", "20-F", "40-F") and x["filingDate"] < cutoff]
    foreign = bool(annual) and annual[-1] in ("20-F", "40-F")
    doc = pc.fetch(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json", f"sec_{int(cik):010d}", ua)
    notes = []
    # 股數
    shares = float(r["finance_shares"]) if r["finance_shares"] else 0.0
    stale = shares > 0 and (date.fromisoformat(cutoff) - date.fromisoformat(r["finance_shares_asof"])).days > STALE_DAYS
    if stale or sym in COVER_ONLY:
        forms = FOREIGN_FORMS if foreign else ("10-Q", "10-K", "10-Q/A", "10-K/A")
        cs = cover_shares(cik, cutoff, forms, CLASS_WEIGHT.get(sym))
        if cs:
            notes.append(COVER_ONLY.get(sym, f"companyfacts 股數期末 {r['finance_shares_asof']} 過舊，改用封面"))
            shares = 0.0
            pre_cover = cs
        else:
            pre_cover = None
    else:
        pre_cover = None
    if pre_cover:
        shares, n, form, filed, url = pre_cover
        out["supp_shares_source"] = f"inline XBRL 封面 {n} 個股類合計（{form} {filed}）{url}"
    elif shares > 0:
        out["supp_shares_source"] = f"companyfacts dei（{r['finance_shares_asof']} 申報 {r['finance_shares_filed']}）"
    else:
        forms = FOREIGN_FORMS if foreign else ("10-Q", "10-K", "10-Q/A", "10-K/A")
        cs = cover_shares(cik, cutoff, forms)
        if not cs:
            return {**out, "supp_class": "D" if foreign else "C", "supp_status": "shares_not_found"}
        shares, n, form, filed, url = cs
        out["supp_shares_source"] = f"inline XBRL 封面 {n} 個股類合計（{form} {filed}）{url}"
    # 權益
    if foreign:
        cls = "D"
        f = latest_fact(doc, [("ifrs-full", "EquityAttributableToOwnersOfParent"), ("us-gaap", "StockholdersEquity"),
                              ("ifrs-full", "Equity")], cutoff)
        if not f:
            return {**out, "supp_class": cls, "supp_status": "equity_not_found"}
        ns, tag, unit, x = f
        fx, fxurl = fx_usd(unit, previous)
        equity = x["val"] * fx
        out.update(supp_fx=fx if unit != "USD" else "",
                   supp_equity_source=f"{ns}:{tag} {unit} 期末 {x['end']} 申報 {x['filed']}" + (f"；匯率 {unit}USD=X" if unit != "USD" else ""))
        if sym == "VEON":
            ratio, why = next((v, w) for d, v, w in VEON_RATIO if cutoff >= d)
        else:
            ratio, why = ADS_RATIO[sym]
        notes.append(f"ADS 比率 {ratio}：{why}")
    elif refresh and age(r["finance_equity_asof"]) > STALE_DAYS:
        # F 類：main 權益過舊（標籤停用），改用含非控制權益標籤（同 B 規則），須比 main 的期末日新
        cls = "F"
        inc = latest_fact(doc, [("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest")], cutoff)
        if inc and inc[3]["end"] > r["finance_equity_asof"]:
            xi = inc[3]
            mi = [y for y in doc["facts"]["us-gaap"].get("MinorityInterest", {}).get("units", {}).get("USD", [])
                  if y.get("end") == xi["end"] and y.get("filed", "9") < cutoff and "start" not in y]
            equity = xi["val"] - (max(mi, key=lambda y: y["filed"])["val"] if mi else 0)
            out["supp_equity_source"] = (f"StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest 期末 {xi['end']}"
                                         + (" − MinorityInterest" if mi else "（無 MinorityInterest，直接採用）"))
            notes.append(f"main 權益期末 {r['finance_equity_asof']} 過舊")
        else:
            equity = None
            notes.append(f"main 權益期末 {r['finance_equity_asof']} 過舊且無較新替代，P/B 留空")
        ratio = 1
    else:
        if det == "equity_not_available_in_usd" or not r["finance_equity"]:
            # B 類規則；股數也缺者（如 LDI）仍歸 C 類，但權益用 B 類的替代標籤
            cls = "B" if det == "equity_not_available_in_usd" else "C"
            inc = latest_fact(doc, [("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest")], cutoff)
            if not inc:
                return {**out, "supp_class": cls, "supp_status": "equity_not_found"}
            _, _, _, xi = inc
            mi = [y for y in doc["facts"]["us-gaap"].get("MinorityInterest", {}).get("units", {}).get("USD", [])
                  if y.get("end") == xi["end"] and y.get("filed", "9") < cutoff and "start" not in y]
            equity = xi["val"] - (max(mi, key=lambda y: y["filed"])["val"] if mi else 0)
            out["supp_equity_source"] = (f"StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest 期末 {xi['end']}"
                                         + (" − MinorityInterest" if mi else "（無 MinorityInterest，直接採用）"))
        else:
            cls = "F" if refresh else "A" if det == "equity_nonpositive" else "C"
            equity = float(r["finance_equity"]) if r["finance_equity"] else None
            out["supp_equity_source"] = f"main finance_equity（期末 {r['finance_equity_asof']}）" if equity is not None else ""
        ratio = 1
    try:
        price_sym = r["price_symbol"]
        close, _ = close_usd(price_sym, previous)
        sf = split_factor(price_sym, previous)
        close *= sf
        if sf != 1:
            notes.append(f"Yahoo close 已回溯調整分割，乘回因子 {sf:g}")
    except (OSError, ValueError, KeyError, IndexError, TypeError) as err:
        return {**out, "supp_class": cls, "supp_status": f"close_unavailable_{type(err).__name__}"}
    if refresh:
        cls = "F"
    cap = close * shares / ratio
    out.update(supp_class=cls, supp_shares=shares, supp_close=close, supp_ads_ratio=ratio,
               supp_ln_market_cap=log(cap))
    if equity is not None and equity > 0:
        out.update(supp_equity_usd=equity, supp_pb=cap / equity, supp_status="estimated_supp")
    else:
        out.update(supp_equity_usd=equity if equity is not None else "", supp_status="cap_only_negative_equity"
                   if equity is not None else "cap_only_equity_missing")
    out["supp_note"] = "；".join(notes)
    return out


def main():
    ua = sec_lib.agent()
    days = sorted(r["date"] for r in csv.DictReader((V4 / "prices" / "prices_v4.csv").open(encoding="utf-8-sig"))
                  if r["symbol"] == "SPY")
    rows = list(csv.DictReader((HERE / "controls_v4.csv").open(encoding="utf-8-sig")))
    out = []
    for r in rows:
        previous = days[bisect_left(days, r["announcement_date"]) - 1]
        s = supplement(r, previous, ua)
        main_sf = ""
        if r["finance_status"] == "estimated_proxy" and s["supp_ln_market_cap"] != "":
            main_sf = split_factor(r["price_symbol"], previous)
            final = (s["supp_ln_market_cap"], s["supp_pb"], "supp_F")
        elif r["finance_status"] == "estimated_proxy":
            sf = split_factor(r["price_symbol"], previous)
            main_sf = sf
            final = (float(r["ln_market_cap_proxy"]) + log(sf), float(r["pb_proxy"]) * sf,
                     "main" if sf == 1 else "main_split_adjusted")
        elif s["supp_ln_market_cap"] != "":
            final = (s["supp_ln_market_cap"], s["supp_pb"], f"supp_{s['supp_class']}")
        else:
            final = ("", "", "missing")
        out.append({"year": r["year"], "slug": r["slug"], "symbol": r["symbol"], "event_type": r["event_type"],
                    "announcement_date": r["announcement_date"], "finance_status_detail": r["finance_status_detail"],
                    **s, "main_split_factor": main_sf, "ln_market_cap_final": final[0], "pb_final": final[1], "finance_final_source": final[2]})
    write_csv(HERE / "controls_supp_v4.csv", out)
    print("supp_status:", Counter((o["supp_class"], o["supp_status"]) for o in out if o["supp_class"]))
    print("final source:", Counter(o["finance_final_source"] for o in out))
    print("pb_final 有值:", sum(o["pb_final"] != "" for o in out))


if __name__ == "__main__":
    main()
