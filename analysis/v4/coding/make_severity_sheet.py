"""T4.1：產生指定年份營運影響事件的嚴重度編碼工作表（只含 UMD 文字欄位，不含任何報酬或 CAR）。

    python analysis/v4/coding/make_severity_sheet.py --year 2024 → severity_sheet_blind_<year>.csv

欄位與 v3 `coding/make_severity_sheet.py` 相同，另加 symbol（判斷 entity_level 所需）。
2024 年以前 UMD 的 magnitude/duration/scope 幾乎全空（見 output/profile.md），因此主要依 description。
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import OPIMPACT, load_new_export, write_csv  # noqa: E402

COLUMNS = ["source_slug", "organization", "symbol", "event_type", "industry", "event_subtype",
           "magnitude", "duration", "scope", "description"]
FORBIDDEN = ("car", "return", "price", "close", "abnormal")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, required=True)
    year = ap.parse_args().year
    events = [e for e in csv.DictReader((HERE.parent / f"events_v4_{year}.csv").open(encoding="utf-8-sig"))
              if e["event_type"] in OPIMPACT]
    umd = load_new_export()
    assert not any(word in col.lower() for col in COLUMNS for word in FORBIDDEN)
    rows = [{"source_slug": e["slug"], "organization": e["organization"], "symbol": e["symbol"],
             "event_type": e["event_type"], **{k: umd[e["slug"]].get(k, "") for k in COLUMNS[4:]}}
            for e in events]
    rows.sort(key=lambda r: r["source_slug"])
    write_csv(HERE / f"severity_sheet_blind_{year}.csv", rows, COLUMNS)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
