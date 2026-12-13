"""Phase 7 f（A2）：2023 年營運影響事件的補充嚴重度編碼，依首次來源原文（規則見 severity_rules_supplement.md）。

    python analysis/v4/coding/code_severity_src_2023.py → severity_src_2023.csv、severity_src_2023.sha256

url 寫 D 表示沿用 review/dates_2023.csv 的 first_source_url。只用公開後約兩週內的描述。
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from src_lib import write_src  # noqa: E402

D = "<first_source>"
E = "https://www.sec.gov/Archives/edgar/data/"
MV = "MOVEit/GoAnywhere file-transfer data theft; no operations affected"
SIEGED = ("N", "unknown", D, "SiegedSec claim; Xona CTO: only monitoring services affected, ITC Global portal accounts deleted")
# slug: (core_halt_src, downtime_src, src_url, src_note)
SRC = {
    "008029ce7244ad4b": ("N", "unknown", D, MV),
    "049345fe966a9653": ("U", "unknown", D, "BlackCat claim only; no company statement on operations"),
    "13ff1fc22c92e78b": ("U", "unknown", D, "Snatch listing; no company statement on operations"),
    "16cb8105ce19294b": ("N", "unknown", D, "data breach notice after malware; data only"),
    "175ad6b74477e179": ("Y", "unknown", E + "1206264/000120626423000158/tpx-20230723.htm",
                         "8-K: shutting down some IT systems temporarily interrupted the Company's operations; resumed by 07-31 filing"),
    "1cc28ddf5e4c9190": ("Y", "unknown", "https://www.thelocal.com/20230323/cyberattack-disrupts-spanish-medicine-distribution",
                         "website, billing and ordering shut down; deliveries to pharmacies delayed or prevented"),
    "2ab63cbd7e95ce85": ("Y", "le1d", "https://www.pcgamer.com/diablo-4-and-other-battlenet-games-are-back-online-after-brutal-weekend-ddos-attack",
                         "Battle.net DDoS made Diablo IV and other games unplayable for hours; attack ended same day"),
    "2f6eacbc75e36a65": ("Y", "gt7d", D, "website, reservations, slot machines, ATMs down; systems restored about 09-20"),
    "2fb965525de99e29": SIEGED,
    "3011ac074d180fa9": ("U", "unknown", D, "bank networks down; which customer services halted not stated"),
    "3258641c64c02739": ("N", "unknown", D, MV),
    "33afc655a78c2d61": ("N", "unknown", D, MV),
    "367d13afbcc36baf": ("N", "unknown", D, "Ring denied ransomware event, pointed to third-party vendor; no service impact"),
    "3a9bd997dfac9718": ("U", "unknown", D, "responding to cyberattack; operations impact not stated"),
    "3af30175e5397677": ("U", "unknown", E + "106040/000119312523088802/d453102d8k.htm",
                         "8-K: disruption to parts of business operations; My Cloud consumer service down; core sales not stated"),
    "3d0ca4383a0e7413": ("U", "unknown", D, "outage reports with DDoS claim; scope and duration not confirmed"),
    "3d922f167e60b031": ("N", "unknown", D, "website DDoS claim only"),
    "3dd7baac520224c2": SIEGED,
    "3f949166af9eb90c": ("N", "unknown", D, "8-K: data theft, ransom paid; customer-facing operations not significantly disrupted"),
    "518421949102cddc": ("U", "unknown", D, "investigating leak-site claim; operations not stated"),
    "5352fc84632d7ab9": ("N", "unknown", D, "exchange filing: non-availability of certain applications and systems at IMS (partial)"),
    "572460d9dad68e0b": ("U", "unknown", D, "repeated Outlook.com outages; Microsoft later confirmed temporary impact on some services"),
    "583aacfa27e38b74": ("N", "unknown", D, "Boeing: incident affects elements of parts and distribution business; flight safety unaffected"),
    "5f6c1df4651a46d8": ("N", "unknown", D, "CDW: isolated to a few servers supporting Sirius Federal"),
    "6241960a22e2a3d0": ("Y", "2to7d", D, "mobile and internet service down for 25M subscribers; restoration within days"),
    "6bee311ad5dde262": ("Y", "2to7d", E + "0000933136/000093313623000103/nsm-20231102.htm",
                         "8-K/A (11-09): systems inaccessible Nov 1-4, customers unable to make payments"),
    "73732dd839ed2d8d": ("N", "unknown", D, MV),
    "74f627d4fffb6555": ("N", "unknown", D, MV),
    "76e77b34f1d72958": ("N", "unknown", D, "ABB 05-12: vast majority of systems and factories up and running, serving customers"),
    "77cf2115a9139d4c": ("N", "unknown", D, MV),
    "78471e416dfb54e3": ("N", "unknown", D, MV),
    "7870d2cb665daa1b": ("N", "unknown", D, "data leak claim; data only"),
    "7ba643182bebf41e": ("N", "unknown", D, "website DDoS only"),
    "83278e66a914762d": ("N", "unknown", E + "1808834/000119312523239623/d494408d8k.htm",
                         "8-K: no major operational impact to any of Progressive Leasing's services"),
    "85e2605428e8c4f7": ("N", "unknown", D, MV),
    "9c4da77aa07191cd": ("U", "unknown", D, "ransomware degraded services for some enterprise customers; extent unclear"),
    "9e78197211c8e363": ("Y", "unknown", E + "1331875/000133187523000064/fnf-20231119.htm",
                         "8-K: incident disrupted title insurance, escrow, title and mortgage transaction services"),
    "aaece684c87e89d1": ("U", "unknown", D, "Daixin leak; operations not stated"),
    "ab4c95c441148540": ("U", "unknown", D, "press release: some systems, operations and portals impacted; possible delays in NA/Brazil"),
    "ac54d2aed30c0924": ("N", "unknown", D, "Cloudflare website downed by DDoS; customer services not affected"),
    "add43e888d746788": ("Y", "gt7d", E + "1000228/000119312523261152/d559192d8k.htm",
                         "8-K: systems taken offline, distribution operations disrupted; still restoring at 10-24 update"),
    "af9776b9980fa616": SIEGED,
    "b342457c15efcfb1": ("Y", "unknown", D, "journalists unable to file stories, website outages at local outlets"),
    "b500bd7d5ce4619d": ("U", "unknown", D, "took certain systems offline; operations impact not stated"),
    "ba0b0d21cb7af994": ("N", "unknown", D, MV),
    "ba0b7920c49ea65b": ("N", "unknown", D, MV),
    "bb31c204b71ab730": ("N", "unknown", D, MV),
    "bb3ca7e355a74e24": ("N", "unknown", D, "Kraft Heinz: systems operating normally, no evidence of attack"),
    "be16ca2ba08eb39f": SIEGED,
    "be394866a9788ad3": ("Y", "2to7d", "https://www.drbicuspid.com/dental-practice/legal-issues/article/15658977/same-cybergang-strikes-schein-again-affecting-some-ecommerce-sites",
                         "e-commerce platform unavailable 11-22, US site restored 11-27 (six days); orders by alternate means"),
    "c1a2de509931f34d": ("N", "unknown", D, "8-K: disrupted isolated portions of IT systems"),
    "c27cabdbad9f5fba": ("U", "unknown", D, "dark-web offer of allegedly stolen files; no statement"),
    "cd81fbdac0dae724": ("U", "unknown", D, "data breach notice after ransomware; operations not stated"),
    "d6ce96cd34bc20e7": ("N", "unknown", D, "8-K: access for a few hours, no impact on products or operations"),
    "dd900d1da92c435b": ("N", "unknown", "https://www.accessnewswire.com/newsroom/en/computers-technology-and-internet/evotec-se-provides-update-on-cyber-attack-748267",
                         "04-10 update: business continuity upheld at all sites; systems disconnected, possible delays (Q2 losses outside window)"),
    "e02ef9a26b95bda4": ("N", "unknown", D, MV),
    "e04c49f6e25028a2": ("N", "unknown", D, "employee files stolen; data only"),
    "e1f882689130dbc9": ("N", "unknown", D, "attendee data leaked; data only"),
    "e25ee55efe289956": ("N", "unknown", D, MV),
    "e964da358e2e5662": ("U", "unknown", E + "833444/000083344423000036/jci-20230927.htm",
                         "8-K: disruptions to parts of business operations; workarounds to continue serving customers"),
    "eaeb0ed9634e79d7": ("N", "unknown", D, MV),
    "fa2996123e223706": ("Y", "2to7d", E + "920371/000092037123000173/ssd-20231019.htm",
                         "8-K 10-19: wide scale disruption of business operations for approximately three days"),
    "fa79c150aac3cf77": ("N", "unknown", D, "XBS: incident detected and contained, limited personal data"),
    "fb60041911741a09": ("N", "unknown", D, MV),
    "fec287faae657259": ("Y", "le1d", D, "about 300 UK restaurants closed for one day"),
}


def main():
    first = {r["slug"]: r["first_source_url"] for r in csv.DictReader(
        (HERE.parent / "review" / "dates_2023.csv").open(encoding="utf-8-sig"))}
    write_src(2023, {s: (c, d, first[s] if u == D else u, n) for s, (c, d, u, n) in SRC.items()})


if __name__ == "__main__":
    main()
