"""主嚴重度編碼（v3 規則）的共用寫出函式；2023 年起使用（2024 的 code_severity_2024.py 保持原樣）。"""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import sha256, write_csv  # noqa: E402


def write_codes(year, codes):
    sheet = {r["source_slug"] for r in csv.DictReader(
        (HERE / f"severity_sheet_blind_{year}.csv").open(encoding="utf-8-sig"))}
    assert sheet == set(codes), ("編碼與工作表不一致", sheet ^ set(codes))
    out = [{"source_slug": s, "downtime": d, "core_halt": c, "ransomware": rw, "entity_level": e, "note": n}
           for s, (d, c, rw, e, n) in sorted(codes.items())]
    for o in out:
        assert o["downtime"] in {"le1d", "2to7d", "gt7d", "unknown"}
        assert o["core_halt"] in {"Y", "N", "U"} and o["ransomware"] in {"Y", "N"}
        assert o["entity_level"] in {"issuer", "subsidiary"}
    dest = HERE / f"severity_coded_{year}.csv"
    write_csv(dest, out)
    digest = sha256(dest)
    (HERE / f"severity_coded_{year}.sha256").write_text(f"{digest}  {dest.name}\n", encoding="utf-8")
    print(f"{len(out)} coded  sha256={digest}")
    for k in ("downtime", "core_halt", "ransomware", "entity_level"):
        print(k, dict(Counter(o[k] for o in out)))
    print("issuer & core_halt=Y:", sum(o["entity_level"] == "issuer" and o["core_halt"] == "Y" for o in out))
