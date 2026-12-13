"""T5.4（A2）：2024 年營運影響事件的補充嚴重度編碼，依首次來源原文（規則見 severity_rules_supplement.md）。

    python analysis/v4/coding/code_severity_src_2024.py → severity_src_2024.csv、severity_src_2024.sha256
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from src_lib import write_src  # noqa: E402

E = "https://www.sec.gov/Archives/edgar/data/"
# slug: (core_halt_src, downtime_src, src_url, src_note)
SRC = {
    "0125ec0cf911480e": ("N", "unknown", E + "790816/000119312524133132/d824906d8k.htm",
                         "8-K: business applications incl. financial reporting disrupted; real estate operations continued in all material respects"),
    "1acd03b3cc43b17d": ("N", "unknown", E + "1018164/000101816424000005/wlfc-20240209.htm",
                         "8-K: some systems offline; continues to operate and service customers with workarounds"),
    "1ec82dfa8d6f49f2": ("U", "unknown", "https://techcrunch.com/2024/03/18/esports-league-postponed-after-players-hacked-midgame",
                         "ALGS NA finals postponed; single tournament of one title, game service itself not stated as halted"),
    "30c1075d1ebae750": ("Y", "unknown", E + "827054/000082705424000153/mchp-20240820.htm",
                         "8-K: facilities operating at less than normal levels; ability to fulfill orders impacted; no recovery timeline"),
    "3ef3fa8bc9da328f": ("Y", "gt7d", "https://wikipedia.com/wiki/2024_Change_Healthcare_ransomware_attack",
                         "Change Healthcare claims/pharmacy services offline from Feb 21, still down two weeks later"),
    "407vbtd76iuqapmf": ("U", "unknown", E + "1860543/000110465924081176/tm2419841d1_8k.htm",
                         "8-K: certain operations affected, systems taken offline; production limits only stated in later Q2 results (outside window)"),
    "5a80950fdbdb7136": ("N", "unknown", E + "45012/000004501224000049/hal-20240821.htm",
                         "8-K: disruptions to business applications supporting aspects of operations; products and services continue to be provided"),
    "61c7225a649e1679": ("N", "unknown", "https://cyber.vumetric.com/security-news/2024/06/03/microsoft-indias-x-account-hijacked-in-roaring-kitty-crypto-scam",
                         "regional X account hijacked; no operations affected"),
    "662ef9b5faa142c0": ("N", "unknown", E + "730272/000119312524179061/d868921d8k.htm",
                         "8-K: ability to serve customers not impacted; systems operational and undisrupted; no encryption"),
    "68fq0lbflpd3xd7i": ("U", "unknown", E + "784199/000078419924000253/aort-20241209.htm",
                         "8-K: continues to provide products; disruptions to some order and shipping processes, largely mitigated"),
    "6966cd5353e6b418": ("N", "unknown", "https://404media.co/fired-employee-allegedly-hacked-disney-worlds-menu-system-to-alter-peanut-allergy-information/",
                         "menu content altered; no operations halted"),
    "8be33c46a7e35fdd": ("N", "unknown", E + "1137774/000119312524033753/d770643d8k.htm",
                         "8-K: no material impact on operations"),
    "8c45974a39dcdf2c": ("U", "unknown", "https://www.gamesradar.com/games/grand-theft-auto/gta-5-and-red-dead-redemption-2-online-services-suffer-outages-in-apparent-ddos-attack-over-gta-onlines-new-anti-cheat-tech",
                         "GTA Online/RDR2 online services intermittent outages; extent and duration not stated by company"),
    "90c7341dc609975e": ("N", "unknown", "https://therecord.media/ransomhub-gang-behind-attack-mexican-airport-operator",
                         "airport display systems affected, IT moved to backup systems; airport operations not stated as halted"),
    "a3ekep0jpej3ucil": ("U", "le1d", "https://www.helpnetsecurity.com/2024/07/31/microsoft-azure-ddos/",
                         "Azure status: ~8h outage of Azure portal and subset of M365/Purview services; partial service set"),
    "ba841c54e6ff54cf": ("N", "unknown", "https://cyber.vumetric.com/security-news/2024/01/08/netgear-hyundai-latest-x-accounts-hacked-to-push-crypto-drainers",
                         "X accounts hijacked; no operations affected"),
    "c0140040b52767e0": ("Y", "unknown", E + "10329/000143774924022743/bset20240715_8k.htm",
                         "8-K: not operating its manufacturing facilities as of report date; restart date not in window"),
    "d0ceea31d8a62d2e": ("N", "unknown", "https://www.sec.gov/Archives/edgar/data/1378789/000095015724000066/form6-k.htm",
                         "6-K: full control of all IT systems, no financial loss"),
    "df2aced715b9ac9d": ("U", "2to7d", E + "1171155/000095017024033954/rlgt-20240319.htm",
                         "8-K: Canadian operations isolated, service delays for Canadian customers, recovery expected within about a week; US and other ops normal"),
    "e1b4cfa27d985630": ("N", "unknown", "https://www.techtarget.com/cybersecurity/news/366612830/American-Water-discloses-breach-utilities-unaffected",
                         "8-K: water and wastewater facilities and operations not impacted; customer portal offline and billing paused"),
    "e480ca428434b678": ("N", "unknown", "https://www.bloomberg.com/news/articles/2024-08-21/mcdonald-s-instagram-hacked-by-promoters-of-grimace-coin",
                         "Instagram account hijacked; no operations affected"),
    "e73bd8976aa08b4f": ("Y", "gt7d", "https://techcrunch.com/2024/01/19/loandepot-outage-drags-into-second-week-after-ransomware-attack",
                         "systems offline from Jan 7, customer payment portals down; partial restoration began Jan 18"),
    "qf8egti63g4ajcwi": ("N", "unknown", E + "1619762/000161976224000114/a6-khoneysuckle19november2.htm",
                         "6-K: disruptions to portions of internal IT; continuity alternatives to keep servicing customers; no indication player-facing systems affected"),
    "b1dea3184b2a8dfc": ("U", "unknown", "https://iol.co.za/business-report/companies/2024-07-12-sibanye-stillwater-falls-victim-to-cybercriminals/",
                         "Sibanye-Stillwater: cyberattack on global IT systems, limited disruption to operations"),
    "d69245468fac2232": ("N", "unknown", E + "71829/000007182924000111/nr-20241029.htm",
                         "8-K: financial/operating reporting systems disrupted; manufacturing and field operations continued in all material respects"),
}

if __name__ == "__main__":
    write_src(2024, SRC)
