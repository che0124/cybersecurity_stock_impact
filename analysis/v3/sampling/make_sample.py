"""從 main 上市比對表中 issuer_mapping_unresolved 的紀錄，以固定種子抽出 100 筆查核樣本。

工作表只含組織與事件描述，不含任何報酬或股價。
    python analysis/v3/sampling/make_sample.py
"""
import csv
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
import analyze  # noqa: E402

SEED = 20261212
N = 100
COLUMNS = ["sample_id", "source_slug", "organization", "country", "industry", "event_type", "reported_date",
           "description", "source_url", "candidate_symbols", "issuer_names"]


def main():
    review = [r for r in analyze.read_csv(analyze.DATA / "listing_review.csv")
              if r["analysis_status"] == "issuer_mapping_unresolved"]
    umd = {}
    for path in (analyze.PREVIOUS_EXPORT, analyze.ORIGINAL_EXPORT):
        for r in analyze.read_csv(path):
            umd[r["slug"]] = r
    pool = sorted(review, key=lambda r: r["source_slug"])
    picked = random.Random(SEED).sample(pool, N)
    rows = []
    for i, r in enumerate(picked, 1):
        u = umd[r["source_slug"]]
        rows.append({"sample_id": i, "source_slug": r["source_slug"], "organization": r["organization"],
                     "country": u.get("country", ""), "industry": u.get("industry", ""),
                     "event_type": u.get("event_type", ""), "reported_date": u.get("reported_date", ""),
                     "description": u.get("description", "")[:600], "source_url": r["source_url"],
                     "candidate_symbols": r.get("candidate_symbols", ""), "issuer_names": r.get("issuer_names", "")})
    with (HERE / "sample_worksheet.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"pool {len(pool)}, sampled {len(rows)}; pool event_type {dict(Counter(umd[r['source_slug']].get('event_type') for r in pool))}")
    print(f"sample event_type {dict(Counter(r['event_type'] for r in rows))}")


if __name__ == "__main__":
    main()
