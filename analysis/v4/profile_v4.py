"""T0.1–T0.2：確認新匯出檔是舊資料的超集合，並依年份產生資料概況。

    python analysis/v4/profile_v4.py   → output/profile.md
"""
from collections import Counter, defaultdict

from common import HERE, OPIMPACT, US, load_main_umd, load_new_export

FIELDS = ["reported_date", "event_date", "description", "source_url", "magnitude", "duration", "scope"]
COMPARE = ["event_type", "reported_date", "event_date", "organization", "source_url", "country"]


def filled(v):
    return v not in ("", "NA", "Undetermined")


def main():
    new = load_new_export()
    old = load_main_umd()
    missing = set(old) - set(new)
    changed = Counter(f for s in set(old) & set(new) for f in COMPARE
                      if old[s].get(f, "").strip() != new[s].get(f, "").strip())
    assert not missing, f"{len(missing)} old slugs missing"
    by = defaultdict(list)
    for r in new.values():
        by[r["event_date"][:4]].append(r)

    out = ["# v4 資料概況（自動產生）", "",
           f"- 新匯出檔 {len(new)} 筆；舊匯出聯集 {len(old)} 筆，全部包含在新檔中。",
           f"- 重疊紀錄在 {', '.join(COMPARE)} 欄位的差異筆數：{dict(changed) or 0}。", "",
           "## 依 event_date 年份：欄位有值比例", "",
           "| 年 | 筆數 | 美國 | 新增（不在舊檔） | " + " | ".join(FIELDS) + " | original_method=1 |",
           "|" + "---|" * (len(FIELDS) + 5)]
    for y in sorted(by):
        rs = by[y]
        cells = [f"{sum(filled(r[f]) for r in rs) / len(rs):.2f}" for f in FIELDS]
        om = sum(r["original_method"] == "1" for r in rs) / len(rs)
        out.append(f"| {y} | {len(rs)} | {sum(r['country'] == US for r in rs)} | "
                   f"{sum(r['slug'] not in old for r in rs)} | " + " | ".join(cells) + f" | {om:.2f} |")
    out += ["", "## 美國紀錄的事件類型", "", "| 年 | Disruptive | Mixed | Exploitive | Undetermined | 營運影響占比 |",
            "|---|---|---|---|---|---|"]
    for y in sorted(by):
        c = Counter(r["event_type"] for r in by[y] if r["country"] == US)
        tot = sum(c.values())
        op = sum(c[t] for t in OPIMPACT)
        out.append(f"| {y} | {c['Disruptive']} | {c['Mixed']} | {c['Exploitive']} | {c['Undetermined']} | "
                   f"{op / tot:.2f} |")
    logs = Counter()
    for r in new.values():
        if "reported_date rule (NA pre-2025)" in r.get("change_log", ""):
            logs["reported_date rule (NA pre-2025)"] += 1
    out += ["", f"- change_log 含 \"enforced reported_date rule (NA pre-2025)\" 的紀錄：{logs.most_common(1)[0][1]} 筆。"]
    (HERE / "output" / "profile.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
