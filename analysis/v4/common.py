"""v4 共用：路徑、讀取新匯出檔、雜湊檢查。"""
import csv
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NEW_EXPORT = ROOT / "new data" / "cyber_events_2026-12-12.csv"
NEW_EXPORT_SHA = "ee9fa3250fc87b635f4bb53b8be6a7a35f9d12868d3a63737f9daf7a70d7aa4b"
CACHE = HERE / ".cache"
US = "United States of America"
OPIMPACT = ("Disruptive", "Mixed")

csv.field_size_limit(10**9)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_new_export(check=True):
    if check and sha256(NEW_EXPORT) != NEW_EXPORT_SHA:
        raise ValueError("new export hash mismatch")
    with NEW_EXPORT.open(encoding="utf-8-sig", newline="") as f:
        rows = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    slugs = [r["slug"] for r in rows]
    if len(slugs) != len(set(slugs)):
        raise ValueError("duplicate slugs in new export")
    return {r["slug"]: r for r in rows}


def load_main_umd():
    """main 的兩份舊匯出（12-02 覆蓋 11-13），透過 v3 的讀取函式。"""
    sys.path[:0] = [str(ROOT / "analysis" / "v3"), str(ROOT)]
    import analyze_v3
    return analyze_v3.load_umd()


def write_csv(path, rows, fields=None):
    fields = fields or list(rows[0])
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
