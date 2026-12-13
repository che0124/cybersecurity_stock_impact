"""review／dates／freeze 的共用函式（依年份）。

- write_listing(year, CONFIRMED, OTHER)：T2.1 上市查核 → review/listing_<year>.csv
- selected(year)：納入事件；2020–2023 年依計畫修正 A3 把 Exploitive 隨機抽到與營運影響同筆數
- write_dates(year, DATES)：T2.2 日期 → review/dates_<year>.csv（只要求 selected 的事件）
- freeze(year)：T2.3 → analysis/v4/events_v4_<year>.csv
"""
import csv
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
sys.path.insert(0, str(V4))
from common import OPIMPACT, sha256, write_csv  # noqa: E402

SEED = 20261212
A3_YEARS = range(2020, 2024)
SEC = "sec"
SOURCE_TYPES = {SEC, "company", "regulator", "media", "claim"}
STATUSES = {"exact", "day_only", "registry_proxy", "umd_source_only"}


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8-sig")))


def write_listing(year, confirmed, other):
    frame = read(V4 / "matching" / f"frame_{year}.csv")
    cand_slugs = {c["slug"] for c in read(V4 / "matching" / f"candidates_{year}.csv")}
    unknown = (set(confirmed) | set(other)) - {r["slug"] for r in frame}
    assert not unknown, unknown
    no_cand = set(confirmed) - cand_slugs
    out = []
    for r in frame:
        s = r["slug"]
        base = {k: r[k] for k in ("slug", "event_date", "organization", "country", "event_type", "frame_group")}
        if s in confirmed:
            st, sym, ex, rel, note = confirmed[s]
            out.append({**base, "listing_status": st, "symbol": sym, "exchange": ex, "relation": rel,
                        "included": 1, "note": note})
        elif s in other:
            st, sym, note = other[s]
            out.append({**base, "listing_status": st, "symbol": sym, "exchange": "", "relation": "",
                        "included": 0, "note": note})
        else:
            st = "name_collision" if s in cand_slugs else "no_direct_match"
            out.append({**base, "listing_status": st, "symbol": "", "exchange": "", "relation": "",
                        "included": 0, "note": ""})
    write_csv(HERE / f"listing_{year}.csv", out)
    print(Counter(o["listing_status"] for o in out))
    print(Counter((o["frame_group"], o["included"]) for o in out))
    print("dup symbol-records", Counter(o["symbol"] for o in out if o["included"]).most_common(5))
    if no_cand:
        print("confirmed without matcher candidate (manual finds):", sorted(no_cand))


def selected(year):
    inc = sorted((r for r in read(HERE / f"listing_{year}.csv") if r["included"] == "1"), key=lambda r: r["slug"])
    op = [r for r in inc if r["event_type"] in OPIMPACT]
    exp = [r for r in inc if r["event_type"] == "Exploitive"]
    if year in A3_YEARS and len(exp) > len(op):
        exp = sorted(random.Random(SEED + year + 1).sample(exp, len(op)), key=lambda r: r["slug"])
    return {r["slug"]: r for r in op + exp}


def write_dates(year, dates):
    listing = selected(year)
    extra = set(dates) - set(listing)
    assert not extra, extra
    out, missing = [], []
    for s, r in listing.items():
        if s not in dates:
            missing.append(r["symbol"])
            continue
        ad, st, url, tm, status, cd, curl, note = dates[s]
        assert st in SOURCE_TYPES and status in STATUSES, (s, st, status)
        out.append({"slug": s, "symbol": r["symbol"], "event_type": r["event_type"],
                    "umd_event_date": r["event_date"], "announcement_date": ad, "first_source_type": st,
                    "first_source_url": url, "first_time_et": tm, "date_status": status,
                    "confirm_date": cd, "confirm_source_url": curl or (url if cd == ad and st in (SEC, "company") else ""),
                    "date_note": note})
    if out:
        write_csv(HERE / f"dates_{year}.csv", out)
    print(f"selected {len(listing)}; dated {len(out)}; missing {len(missing)}: {missing}")
    print(Counter(o["first_source_type"] for o in out))
    print("announcement vs umd_event_date:",
          Counter("same" if o["announcement_date"] == o["umd_event_date"] else
                  ("later" if o["announcement_date"] > o["umd_event_date"] else "earlier") for o in out))


COLS = ["slug", "organization", "country", "event_type", "umd_event_date", "symbol", "exchange", "relation",
        "announcement_date", "first_time_et", "first_source_type", "first_source_url", "date_status",
        "confirm_date", "confirm_source_url", "announce_year", "date_note"]


def freeze(year):
    listing = selected(year)
    dates = read(HERE / f"dates_{year}.csv")
    assert {d["slug"] for d in dates} == set(listing), "dates 與 selected 不一致"
    out = []
    for d in sorted(dates, key=lambda d: (d["announcement_date"], d["slug"])):
        r = listing[d["slug"]]
        assert d["symbol"] == r["symbol"] and d["event_type"] == r["event_type"]
        row = {**d, "organization": r["organization"], "country": r["country"],
               "exchange": r["exchange"], "relation": r["relation"],
               "announce_year": d["announcement_date"][:4]}
        out.append({c: row[c] for c in COLS})
    dest = V4 / f"events_v4_{year}.csv"
    write_csv(dest, out)
    print(f"{len(out)} events → {dest.name}  sha256={sha256(dest)}")
    print(Counter(o["event_type"] for o in out))
    print("announce_year:", Counter(o["announce_year"] for o in out))
    print("date_status:", Counter(o["date_status"] for o in out))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="freeze events_v4_<year>.csv")
    ap.add_argument("--year", type=int, required=True)
    freeze(ap.parse_args().year)
