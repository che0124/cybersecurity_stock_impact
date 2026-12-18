"""T6.1：合併 main 192 筆與 v4 新期間事件（規則見 docs/tasks_v4.md T6.1a–c）。

    python analysis/v4/merge_v4.py → analysis/v4/merged_v4.csv、merged_v4_dropped.csv、merged_v4_checks.md

不含任何報酬或 CAR 欄位。main 的檔案（data/、analysis/v3/）只讀。
"""
import csv
import sys
from bisect import bisect_left
from collections import Counter
from pathlib import Path

V4 = Path(__file__).resolve().parent
ROOT = V4.parent.parent
sys.path.insert(0, str(V4))
sys.path.insert(0, str(V4 / "sec"))
import sec_lib  # noqa: E402
from common import write_csv  # noqa: E402

T0_MIN = "2021-04-16"  # A4
YEARS = (2021, 2022, 2023, 2024)
OPIMPACT = {"Disruptive": 1, "Mixed": 1, "Exploitive": 0}
TAGGED = {"1.01", "2.01", "2.02", "2.05", "5.02"}
# 同股同 t0 的重複：保留原始紀錄（其他紀錄在 date_note 中併入的那一筆），依 main 先例（ABT）
KEEP = {"b27fccc8e979db2b", "d40b51bf3d593fa8", "238f5eead915a7b5", "7a40102aeb2f8a91", "9d6a12c34a37d8f7"}
NOTES = {"183b028a6b564c97": "使用者決定納入（2026-12-12）：公司稱為內部錯誤、非資安事件；UMD 列為 Exploitive"}


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def calendar():
    days = {r["date"] for r in read(ROOT / "data" / "prices.csv") if r["symbol"] == "SPY"}
    days |= {r["date"] for r in read(V4 / "prices" / "prices_v4.csv") if r["symbol"] == "SPY"}
    return sorted(days)


def on_or_next(days, d):
    return days[bisect_left(days, d)] if d else ""


def filings_check(cik, t0, days, cache):
    """[t0−1, t0+1] 交易日內申報的 8-K／8-K/A 的 items。"""
    if not cik:
        return dict(earnings_202_auto="", any_tagged_8k_auto="", filing_check_status="cik_missing", filing_items_auto="")
    i = days.index(t0)
    lo, hi = days[i - 1], days[i + 1]
    if cik not in cache:
        cache[cik] = sec_lib.submissions(cik)[1]
    rows = cache[cik]
    if not any(r["filingDate"] <= lo for r in rows):
        return dict(earnings_202_auto="", any_tagged_8k_auto="", filing_check_status="filing_history_incomplete",
                    filing_items_auto="")
    hits = [r for r in rows if lo <= r["filingDate"] <= hi and r["form"] in ("8-K", "8-K/A")]
    items = {x.strip() for r in hits for x in r["items"].split(",") if x.strip()}
    files_8k = any(r["form"] in ("8-K", "10-Q", "10-K") for r in rows if r["filingDate"] <= hi)
    status = "ok" if files_8k else "foreign_6k_no_items"
    return dict(earnings_202_auto=int("2.02" in items), any_tagged_8k_auto=int(bool(items & TAGGED)),
                filing_check_status=status,
                filing_items_auto=" ; ".join(f"{r['filingDate']}:{r['items']}" for r in hits))


def main_rows():
    events = {r["source_slug"]: r for r in read(ROOT / "data/raw/events.csv")}
    v3 = read(ROOT / "analysis" / "v3" / "output" / "events_v3.csv")
    sev = {r["source_slug"]: r for r in read(ROOT / "analysis" / "v3" / "coding" / "severity_coded.csv")}
    ctl = {r["source_slug"]: r for r in read(V4 / "controls" / "controls_main_v4.csv")}
    out = []
    for v in v3:
        e, s, c = events[v["source_slug"]], sev.get(v["source_slug"], {}), ctl[v["source_slug"]]
        assert e["t0"] == v["t0"] and e["event_type"] == v["event_type"], v["source_slug"]
        for k in ("downtime", "core_halt", "entity_level"):  # v3 events 與凍結編碼一致
            assert (s.get(k) or "") == v[k], (v["source_slug"], k)
        out.append(dict(
            period="main", year=e["announcement_date"][:4], source_slug=e["source_slug"], symbol=e["symbol"],
            cik=e["cik"], organization=e["organization"], relation=e["relation_source"], event_type=e["event_type"],
            opimpact=OPIMPACT.get(e["event_type"], ""), announcement_date=e["announcement_date"], t0=e["t0"],
            t0_rule="main", confirm_t0=v["audit_t0"], status_main=e["analysis_status"], price_coverage="",
            downtime=s.get("downtime", ""), core_halt=s.get("core_halt", ""), entity_level=s.get("entity_level", ""),
            core_halt_src="", downtime_src="", ln_market_cap_final=c["ln_market_cap_final"], pb_final=c["pb_final"],
            finance_final_source=c["finance_final_source"], confound_status_prior=e["confound_status"], merge_note=""))
    return out


def new_rows(days):
    ev, sev, src = {}, {}, {}
    for y in YEARS:
        ev |= {r["slug"]: r for r in read(V4 / f"events_v4_{y}.csv")}
        sev |= {r["source_slug"]: r for r in read(V4 / "coding" / f"severity_coded_{y}.csv")}
        src |= {r["source_slug"]: r for r in read(V4 / "coding" / f"severity_src_{y}.csv")}
    ctl = {r["slug"]: r for r in read(V4 / "controls" / "controls_v4.csv")}
    supp = {r["slug"]: r for r in read(V4 / "controls" / "controls_supp_v4.csv")}
    out = []
    for t in read(V4 / "prices" / "t0_v4.csv"):
        if t["t0"] < T0_MIN:
            continue
        e, s, x, c, sp = ev[t["slug"]], sev.get(t["slug"], {}), src.get(t["slug"], {}), ctl[t["slug"]], supp[t["slug"]]
        out.append(dict(
            period="new", year=t["year"], source_slug=t["slug"], symbol=t["symbol"], cik=c["cik"],
            organization=e["organization"], relation=e["relation"], event_type=e["event_type"],
            opimpact=OPIMPACT.get(e["event_type"], ""), announcement_date=t["announcement_date"], t0=t["t0"],
            t0_rule=t["t0_rule"], confirm_t0=on_or_next(days, e["confirm_date"]), status_main="",
            price_coverage=t["price_coverage"], downtime=s.get("downtime", ""), core_halt=s.get("core_halt", ""),
            entity_level=s.get("entity_level", ""), core_halt_src=x.get("core_halt_src", ""),
            downtime_src=x.get("downtime_src", ""), ln_market_cap_final=sp["ln_market_cap_final"],
            pb_final=sp["pb_final"], finance_final_source=sp["finance_final_source"],
            confound_status_prior=c["confound_status"], merge_note=NOTES.get(t["slug"], "")))
    return out


def main():
    days = calendar()
    rows = main_rows() + new_rows(days)
    groups = {}
    for r in rows:
        groups.setdefault((r["symbol"], r["t0"]), []).append(r)
    kept, dropped = [], []
    for (sym, t0), g in groups.items():
        if len(g) == 1:
            kept.append(g[0])
            continue
        keep = [r for r in g if r["source_slug"] in KEEP]
        assert len(keep) == 1, (sym, t0, [r["source_slug"] for r in g])
        kept.append(keep[0])
        for r in g:
            if r is not keep[0]:
                dropped.append({**r, "drop_reason": f"同股同 t0，與 {keep[0]['source_slug']} 為同一事件（date_rule 第 1 節），保留原始紀錄"})
    assert not set(KEEP) - {r["source_slug"] for r in kept}
    assert len({(r["symbol"], r["t0"]) for r in kept}) == len(kept)
    cache = {}
    for r in kept:
        r.update(filings_check(r["cik"], r["t0"], days, cache))
    kept.sort(key=lambda r: (r["period"] != "main", r["t0"], r["symbol"]))
    write_csv(V4 / "merged_v4.csv", kept)
    write_csv(V4 / "merged_v4_dropped.csv", dropped)

    # 檢查：與 v3 人工查證、既有 confound_status 比對
    lines = ["# T6.1 合併檢查（不含任何報酬）", ""]
    manual = {r["source_slug"]: r for r in read(ROOT / "analysis" / "v3" / "inputs" / "opimpact_8k_items.csv")}
    by = {r["source_slug"]: r for r in kept}
    lines += ["## v3 人工查證的營運影響 8-K（Item 2.02）與自動判定", "", "| slug | symbol | 人工 | 自動 | 自動 items |", "|---|---|---|---|---|"]
    for s, m in manual.items():
        r = by[s]
        lines.append(f"| {s} | {m['symbol']} | {m['earnings_202']} | {r['earnings_202_auto']} | {r['filing_items_auto']} |")
    lines += ["", "## any_tagged_8k_auto 與既有 confound_status（main／T7.7）不一致", "", "| period | symbol | t0 | 既有 | 自動 | items |", "|---|---|---|---|---|---|"]
    for r in kept:
        prior = {"recorded_8k": 1, "no_tagged_8k_found": 0}.get(r["confound_status_prior"])
        if prior is not None and r["any_tagged_8k_auto"] != "" and prior != r["any_tagged_8k_auto"]:
            lines.append(f"| {r['period']} | {r['symbol']} | {r['t0']} | {r['confound_status_prior']} | {r['any_tagged_8k_auto']} | {r['filing_items_auto']} |")
    (V4 / "merged_v4_checks.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("kept:", len(kept), Counter(r["period"] for r in kept), "dropped:", len(dropped))
    for p in ("main", "new"):
        k = [r for r in kept if r["period"] == p]
        print(p, "event_type:", Counter(r["event_type"] for r in k))
        print(p, "filing_check:", Counter(r["filing_check_status"] for r in k),
              "earnings_202:", Counter(r["earnings_202_auto"] for r in k), "any_tagged:", Counter(r["any_tagged_8k_auto"] for r in k))
        print(p, "RQ2b 處理組（issuer 且 core_halt=Y）:", sum(r["opimpact"] == 1 and r["entity_level"] == "issuer" and r["core_halt"] == "Y" for r in k),
              "；RQ2b-S:", sum(r["opimpact"] == 1 and r["entity_level"] == "issuer" and r["core_halt_src"] == "Y" for r in k))
    print("new price_coverage:", Counter(r["price_coverage"] for r in kept if r["period"] == "new"))


if __name__ == "__main__":
    main()
