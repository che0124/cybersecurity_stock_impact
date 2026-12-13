"""補充嚴重度編碼（A2）的共用寫出函式。"""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import sha256, write_csv  # noqa: E402


def write_src(year, src):
    sheet = {r["source_slug"] for r in csv.DictReader(
        (HERE / f"severity_sheet_blind_{year}.csv").open(encoding="utf-8-sig"))}
    assert sheet == set(src), ("補充編碼與工作表不一致", sheet ^ set(src))
    out = []
    for s, (c, d, url, note) in sorted(src.items()):
        assert c in {"Y", "N", "U"} and d in {"le1d", "2to7d", "gt7d", "unknown"} and url.startswith("http")
        out.append({"source_slug": s, "core_halt_src": c, "downtime_src": d, "src_url": url, "src_note": note})
    dest = HERE / f"severity_src_{year}.csv"
    write_csv(dest, out)
    digest = sha256(dest)
    (HERE / f"severity_src_{year}.sha256").write_text(f"{digest}  {dest.name}\n", encoding="utf-8")
    main = {r["source_slug"]: r for r in csv.DictReader(
        (HERE / f"severity_coded_{year}.csv").open(encoding="utf-8-sig"))}
    print(f"{len(out)} coded  sha256={digest}")
    print("core_halt_src", dict(Counter(o["core_halt_src"] for o in out)),
          "downtime_src", dict(Counter(o["downtime_src"] for o in out)))
    print("main→src core_halt:", dict(Counter(f"{main[o['source_slug']]['core_halt']}→{o['core_halt_src']}" for o in out)))
    print("issuer & core_halt_src=Y:",
          sum(main[o["source_slug"]]["entity_level"] == "issuer" and o["core_halt_src"] == "Y" for o in out))
