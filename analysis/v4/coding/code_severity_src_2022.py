"""Phase 7 f（A2）：2022 年營運影響事件的補充嚴重度編碼，依首次來源原文（規則見 severity_rules_supplement.md）。

    python analysis/v4/coding/code_severity_src_2022.py → severity_src_2022.csv、severity_src_2022.sha256

url 寫 D 表示沿用 review/dates_2022.csv 的 first_source_url。只用公開後約兩週內的描述。
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from src_lib import write_src  # noqa: E402

D = "<first_source>"
CLAIM = ("U", "unknown", D, "hacktivist DDoS claim only; no company statement on impact")
# slug: (core_halt_src, downtime_src, src_url, src_note)
SRC = {
    "03fe076ef70686f2": CLAIM,
    "238545c29b25da17": CLAIM,
    "277912eef48667fc": ("N", "unknown", D, "social media accounts hijacked; park operations unaffected"),
    "3633e8887ae68588": ("U", "unknown", D, "AMD aware of claim and investigating; operations not stated"),
    "382e2c3005de8a7e": CLAIM,
    "40df0a4496e30ec1": ("U", "unknown", D, "Coca-Cola investigating claim; operations not stated"),
    "42125f015bd81d8a": ("U", "unknown", D, "10-Q: ransomware impacts certain products and services and internal systems; extent unclear"),
    "506f1c36363d0e22": ("N", "unknown", D, "data breach notice; data only"),
    "5bc0b41c6e104aa8": CLAIM,
    "654945e0dd26f0f7": ("Y", "gt7d", D, "shut down global operating systems; operations still limited more than a week later"),
    "6bae8871a3d4350b": ("Y", "gt7d", D, "KA-SAT consumer broadband interrupted, modems disabled; restoration took weeks"),
    "6c2f7ce10aaad971": ("Y", "unknown", D, "streaming and account access down during World Cup semifinal; restored about a day later"),
    "6e55f2b5d7d219ed": ("U", "unknown", D, "data breach notice after encryption; operations not stated"),
    "7d87775d56177c20": ("U", "unknown", D, "Jeppesen: some flight-planning products and NOTAM data disrupted; partial"),
    "89f3fe1f19c03d01": ("N", "unknown", D, "Globant: limited section of code repository accessed; no operations impact"),
    "96235c09b6e7d736": ("U", "unknown", D, "ransomware locked servers; operations impact not reported"),
    "9c6dfd2d07073832": ("N", "unknown", D, "data breach confirmation; data only"),
    "a9406efec70a883e": ("N", "unknown", D, "customer account takeovers; service operations unaffected"),
    "b27fccc8e979db2b": ("Y", "gt7d", "https://news.agcocorp.com/2022-05-16-AGCO-Provides-Update-on-Recovery-from-Ransomware-Cyber-Attack",
                         "production sites affected from 05-05; majority resumed by 05-16 update"),
    "b2a776a506d1eb9c": ("U", "unknown", D, "leak-site samples only; no statement"),
    "b3736d24801d8eca": ("N", "unknown", D, "DDoS claim on support webpage only"),
    "b5302436f806a3d7": ("U", "unknown", D, "8-K: business continuity plans activated; impact undetermined"),
    "be5d5551300b862b": ("Y", "2to7d", "https://news.brp.com/news-releases/news-release-details/brp-resumes-operations-after-cyberattack",
                         "operations suspended 08-08; manufacturing sites ramping up 08-15"),
    "c6cc63ae80875639": ("U", "unknown", D, "leak-site claim only"),
    "cb4b54f9be66d206": CLAIM,
    "d011cbd237f31f50": ("N", "unknown", D, "hospitals remained operational and continued patient care with backup processes; critical applications largely restored"),
    "d3b26135ce9b1207": ("N", "unknown", D, "impact expected to be limited; outlook unchanged; business continuity protocols activated"),
    "d598cd7a4c117543": ("U", "unknown", D, "presale overwhelmed by bots, public on-sale for one tour canceled; overall ticketing not stated halted"),
    "db2b502218948d17": ("N", "unknown", "https://www.sec.gov/Archives/edgar/data/76334/000007633422000009/ph-20220314.htm",
                         "8-K: no significant financial or operational impact"),
    "df3cb17736425c0f": ("N", "unknown", D, "past data breaches disclosed; data only"),
    "f2e15a04f4ee620f": ("Y", "2to7d", D, "4G/5G, fixed voice, TV, SMS down from 02-07 night; 4G partly restored by 02-09"),
    "f2f20aad0562bbbc": ("N", "unknown", D, "DDoS claim on website only"),
    "f8194492eabdbe04": ("N", "unknown", D, "Eni: limited consequences given quick detection"),
    "f848d8d82bfe34fb": ("N", "unknown", D, "website/Twitter defaced by insider; publishing continued"),
}


def main():
    first = {r["slug"]: (r["first_source_url"] if r["first_source_url"].startswith("http") else "https://" + r["first_source_url"])
             for r in csv.DictReader(
        (HERE.parent / "review" / "dates_2022.csv").open(encoding="utf-8-sig"))}
    write_src(2022, {s: (c, d, first[s] if u == D else u, n) for s, (c, d, u, n) in SRC.items()})


if __name__ == "__main__":
    main()
