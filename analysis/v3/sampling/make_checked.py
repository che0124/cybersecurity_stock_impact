"""T3.2：把 100 筆抽樣的人工上市查核結果寫成 sample_checked.csv。

查核原則（見 docs/tasks_v3.md T3.2）：
- 判斷事件當時，該組織或其控股母公司是否在美國交易所（NYSE / Nasdaq / NYSE American）上市；
  OTC 掛牌不算。狀態沿用 main listing_review.csv 的類別，另加 undetermined_victim
  （受害者身分未揭露，無法判定）。
- 時間上限：每筆最多一次網路查證。政府、公部門、教育、宗教、非營利、個人，
  以及明顯的非美國未上市民營機構，依常識分類，basis 標為 judgement，不另查證。
- match_tier：strict = 已確認上市且自身系統受影響；lenient = 已確認上市但事件僅為
  未證實宣稱或經由第三方；none = 無法對到。
"""

import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHEET = HERE / "sample_worksheet.csv"
OUT = HERE / "sample_checked.csv"

BASIS = {
    "gov": ("not_us_exchange_listed", "政府、公部門或國營機構"),
    "np": ("not_us_exchange_listed", "教育、醫療、宗教、基金會或非營利機構"),
    "person": ("not_us_exchange_listed", "個人"),
    "private": ("not_us_exchange_listed", "非美國未上市民營機構"),
    "foreign": ("not_us_exchange_listed", "母公司僅在境外交易所或美國 OTC 掛牌"),
    "undisclosed": ("undetermined_victim", "受害者身分未揭露，無法判定"),
    "vendor": ("nonvictim_role", "紀錄為產品漏洞或供應商，非單一受害發行人"),
}

CODES = {
    1: "foreign", 2: "gov", 3: "private", 4: "np", 5: "private", 6: "private",
    7: "gov", 8: "foreign", 9: "gov", 10: "np", 11: "foreign", 12: "foreign",
    13: "foreign", 14: "gov", 15: "undisclosed", 16: "private", 18: "gov",
    19: "undisclosed", 20: "foreign", 21: "private", 22: "undisclosed",
    23: "undisclosed", 24: "gov", 25: "foreign", 27: "private", 28: "undisclosed",
    29: "gov", 30: "undisclosed", 31: "private", 32: "foreign", 33: "private",
    34: "gov", 35: "undisclosed", 36: "private", 37: "undisclosed", 38: "np",
    39: "undisclosed", 40: "undisclosed", 41: "private", 42: "private",
    43: "private", 44: "private", 46: "private", 47: "private", 48: "foreign",
    49: "np", 50: "gov", 51: "gov", 52: "private", 53: "foreign", 54: "private",
    55: "undisclosed", 56: "undisclosed", 57: "undisclosed", 58: "np", 59: "gov",
    60: "np", 61: "gov", 63: "gov", 64: "private", 65: "gov", 66: "foreign",
    67: "private", 69: "gov", 70: "foreign", 71: "private", 72: "private",
    73: "np", 74: "np", 75: "vendor", 76: "undisclosed", 77: "private",
    78: "private", 79: "undisclosed", 80: "undisclosed", 81: "private",
    82: "undisclosed", 83: "vendor", 84: "gov", 85: "gov", 86: "gov",
    87: "private", 88: "gov", 89: "gov", 90: "gov", 91: "person", 92: "foreign",
    93: "private", 94: "private", 95: "gov", 97: "gov", 98: "private",
    99: "foreign", 100: "foreign",
}

# 有實際查證的筆數：status, symbol, tier, note, evidence
VERIFIED = {
    17: ("confirmed_exchange_listing", "GLBE", "strict",
         "Global-e 自身雲端系統遭存取（Ledger 等品牌訂單資料）；GLBE 於 Nasdaq 上市",
         "https://www.theregister.com/2026/01/06/ledger_globale_breach/"),
    26: ("confirmed_exchange_listing", "PBR", "lenient",
         "Everest 勒索軟體宣稱竊取資料，經由服務供應商；Petrobras 官方確認未查到原始聲明；PBR 為 NYSE ADR",
         "https://hackread.com/everest-ransomware-brazil-petrobras-breach/"),
    45: ("delisted_before_event", "ZCAR", "none",
         "Nasdaq 於 2025-05-08 停牌、2025-06-20 下市決定確定；事件 2025-06-09 後已非交易所交易",
         "https://www.sec.gov/Archives/edgar/data/1854275/000135445725000706/zcardelistreason.txt"),
    62: ("confirmed_controlled_subsidiary", "DIS", "lenient",
         "Anubis 宣稱經由合作承包商取得 64GB 工程資料；Disney 未回應、未證實；Disneyland Paris 為 Disney 全資子公司",
         "https://hackread.com/anubis-ransomware-lists-disneyland-paris-new-victim/"),
    68: ("confirmed_controlled_subsidiary", "EVTC", "strict",
         "Evertec 8-K 揭露子公司 Sinqia 的 Pix 環境遭未授權交易並暫停 Pix；8-K 日期 2025-08-29 早於 UMD 日期",
         "https://www.sec.gov/Archives/edgar/data/1559865/000155986525000043/evtc-20250829.htm"),
    96: ("not_us_exchange_listed", "", "none",
         "俄羅斯聖彼得堡乳品廠，查無美國交易所上市母公司",
         "https://dairynews.today/news/piskaryovsky_dairy_plant_resumes_production_after_ddos_attack_4602044.html"),
}

NOTES = {
    19: "BigCommerce（平台，現 Commerce / CMRC）為供應商；受害商家未揭露",
    66: "母公司 Hitachi 已於 2012 年自 NYSE 下市",
    83: "Juniper 路由器漏洞紀錄，非 Juniper 自身受害",
    1: "Asahi 僅 OTC ADR", 12: "Origin Energy 僅 OTC", 92: "Origin Energy 僅 OTC",
    32: "Ansell 僅 OTC ADR", 53: "良品計畫僅 OTC", 100: "LVMH 僅 OTC ADR",
    99: "Toppan 僅 OTC", 70: "Rostelecom 無美國交易所掛牌",
}


def main():
    rows = list(csv.DictReader(SHEET.open(encoding="utf-8-sig")))
    assert len(rows) == 100
    out = []
    for r in rows:
        sid = int(r["sample_id"])
        if sid in VERIFIED:
            status, sym, tier, note, url = VERIFIED[sid]
            basis = "web_verified"
        else:
            code = CODES[sid]
            status, note = BASIS[code]
            sym, tier, url = "", "none", ""
            note = NOTES.get(sid, note)
            basis = "judgement"
        out.append({
            "sample_id": sid, "source_slug": r["source_slug"],
            "organization": r["organization"], "event_type": r["event_type"],
            "reported_date": r["reported_date"], "check_status": status,
            "symbol": sym, "match_tier": tier, "basis": basis,
            "note": note, "evidence_url": url,
        })
    assert set(CODES) | set(VERIFIED) == set(range(1, 101))
    assert not set(CODES) & set(VERIFIED)
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(Counter(x["check_status"] for x in out))
    print(Counter(x["match_tier"] for x in out))
    est = yield_estimate(out)
    (HERE / "yield_v3.json").write_text(json.dumps(est, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    print(json.dumps(est, ensure_ascii=False, indent=2))


POOL = {"total": 1779, "opimpact": 621 + 168}  # Disruptive + Mixed，見 make_sample.py 輸出


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def yield_estimate(out):
    op = [x for x in out if x["event_type"] in ("Disruptive", "Mixed")]
    res = {}
    for label, rows, N, tiers in [
        ("strict_all", out, POOL["total"], {"strict"}),
        ("lenient_all", out, POOL["total"], {"strict", "lenient"}),
        ("lenient_opimpact", op, POOL["opimpact"], {"strict", "lenient"}),
    ]:
        k, n = sum(x["match_tier"] in tiers for x in rows), len(rows)
        lo, hi = wilson(k, n)
        res[label] = {"k": k, "n": n, "rate": round(k / n, 4),
                      "wilson95": [round(lo, 4), round(hi, 4)], "pool": N,
                      "projected": round(k / n * N),
                      "projected95": [round(lo * N), round(hi * N)]}
    res["undetermined_victim"] = sum(x["check_status"] == "undetermined_victim" for x in out)
    return res


if __name__ == "__main__":
    main()
