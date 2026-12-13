"""Phase 7 f（A2）：2021 年營運影響事件的補充嚴重度編碼，依首次來源原文（規則見 severity_rules_supplement.md）。

    python analysis/v4/coding/code_severity_src_2021.py → severity_src_2021.csv、severity_src_2021.sha256

url 寫 D 表示沿用 review/dates_2021.csv 的 first_source_url。只用公開後約兩週內的描述；
未能逐字核對原文的停機範圍與天數一律從保守（U／unknown）。
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from src_lib import write_src  # noqa: E402

D = "<first_source>"
CLAIM = ("U", "unknown", D, "leak-site or actor claim only; no company statement on operations")
NOTICE = ("N", "unknown", D, "data security incident notice; data only")
# slug: (core_halt_src, downtime_src, src_url, src_note)
SRC = {
    "0be6edb78c673477": ("U", "unknown", D, "report of cyber attack; operations not stated"),
    "12f804876004fb14": NOTICE,
    "1383b1a6fbfd8dbc": ("U", "unknown", D, "data breach disclosure after ransomware; operations not stated"),
    # T7.6d（2026-12）：以下 6 筆依首次來源原文重編（原版憑記憶撰寫；RLGT 原依據為 2022 年資料外洩通報）
    "17f9ed69be3d6312": ("U", "unknown", D, "8-K 12-13: ransomware 'impacting its operational and information technology systems, which has caused service delays for many of its customers'; 'all the Company's locations are operational'; partial"),
    "1c0da608d111ca0c": ("N", "unknown", D, "claimed credential exfiltration; data only"),
    "1e1cd5e4dc73d503": ("U", "unknown", D, "8-K: delay in parts of brewery operations, production and shipments; partial"),
    "20aafee385b2a42a": ("N", "unknown", D, "Accenture statement (quoted by TechTarget/Euronews; first source 403): 'restored affected systems from backup' ... 'no impact on Accenture's operations, or on our clients' systems'"),
    "255f15fb51e76a56": ("N", "unknown", D, "malware disrupted some IT systems; limited impact on operations"),
    "4c0769fad76543a5": ("Y", "unknown", D, "production halted at manufacturing sites; website and internal operations disrupted"),
    "5a03a5e0f2db7d88": CLAIM,
    "6546b89c569ac59e": ("U", "unknown", D, "8-K 12-27: 'shutting down its servers and systems'; 'isolated a portion of its technical environment'; 'returning to normal levels of operations'; extent unclear"),
    "760694b78e6d458e": ("U", "unknown", D, "Ultrapar: operations back to normal after attack; extent and length unclear"),
    "7ed7005d351017c2": ("U", "unknown", D, "Nefilim listing; company acknowledged incident; operations not stated"),
    "80a6111a0d8f94a1": ("U", "unknown", D, "CompuCom confirms ongoing outage of some customer-facing services; partial"),
    "80df95583e88092a": ("U", "unknown", D, "malware incident notice; operations not stated"),
    "9267a24b0bec8945": ("U", "unknown", D, "Krebs 09-15: 'widespread system outage'; >1,000 employees unable to do customer support for Verizon; company: 'business activities at several facilities have been temporarily disrupted'; partial"),
    "98f452e404989124": ("U", "unknown", D, "network disruption impacting certain systems incl. corporate email; partial"),
    "a29901c14159fe98": ("N", "unknown", "https://www.sec.gov/Archives/edgar/data/1356576/000110465921143758/tm2133976d1_ex99-1.htm", "press release (8-K EX-99.1): 'no significant impact on the business'; 'continues to operate without interruption'"),
    "b3093bf782702b39": ("U", "unknown", D, "ransomware impacting parts of operational and IT systems; partial"),
    "b82a35f5fd366da4": NOTICE,
    "f98b8839bdff45ab": ("U", "unknown", "https://www.sec.gov/Archives/edgar/data/912752/000119312521300540/d245680dex991.htm", "press release (8-K EX-99.1): 'certain office and operational networks were disrupted'; 'disruption to parts of the Company's business, including certain aspects of its provision of local advertisements'; partial (was Y from unverified media summary)"),
}


def main():
    first = {r["slug"]: (r["first_source_url"] if r["first_source_url"].startswith("http") else "https://" + r["first_source_url"])
             for r in csv.DictReader(
        (HERE.parent / "review" / "dates_2021.csv").open(encoding="utf-8-sig"))}
    write_src(2021, {s: (c, d, first[s] if u == D else u, n) for s, (c, d, u, n) in SRC.items()})


if __name__ == "__main__":
    main()
