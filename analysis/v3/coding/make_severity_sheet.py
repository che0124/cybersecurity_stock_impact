"""產生嚴重度編碼工作表（只含 UMD 文字欄位，不含任何報酬或 CAR）。

    python analysis/v3/coding/make_severity_sheet.py
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
import analyze  # noqa: E402

COLUMNS = ["source_slug", "organization", "event_type", "industry", "event_subtype",
           "magnitude", "duration", "scope", "description"]
FORBIDDEN = ("car", "return", "price", "close", "abnormal")


def main():
    events = [r for r in analyze.read_csv(analyze.DATA / "raw/events.csv")
              if r["analysis_status"] in analyze.CAR_SAMPLE_ESTIMATION_MINIMUMS
              and r["event_type"] in {"Disruptive", "Mixed"}]
    umd = {}
    for path in (analyze.PREVIOUS_EXPORT, analyze.ORIGINAL_EXPORT):
        for r in analyze.read_csv(path):
            umd[r["slug"]] = r
    assert not any(word in col.lower() for col in COLUMNS for word in FORBIDDEN)
    rows = [{"source_slug": e["source_slug"], "organization": e["organization"], "event_type": e["event_type"],
             **{k: umd[e["source_slug"]].get(k, "") for k in COLUMNS[3:]}} for e in events]
    rows.sort(key=lambda r: r["source_slug"])
    with (HERE / "severity_sheet_blind.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
