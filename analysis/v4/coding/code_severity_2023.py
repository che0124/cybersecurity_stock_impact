"""T4.1（Phase 7 f）：2023 年營運影響事件的主嚴重度編碼（依 v3 `coding/severity_rules.md`；只看工作表，不看 CAR）。

    python analysis/v4/coding/code_severity_2023.py → severity_coded_2023.csv、severity_coded_2023.sha256

2023 年 UMD 的 magnitude/duration/scope 全為 NA，只依 description。沿用 2024 的判例：
- 「some operations impacted」、只有勒索軟體宣稱 → core_halt U；
- 寫明只是資料外洩（含 MOVEit／GoAnywhere 檔案傳輸漏洞竊資）、只有官網 DDoS、只有部分 IT 系統 → N；
- ransomware 依字面：文字提到 ransomware／ransom 才編 Y（只寫 Cl0p gang 者編 N）。
單一編碼者（Claude）。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from code_lib import write_codes  # noqa: E402

MV = "MOVEit data breach; data theft only"
SIEGED = "SiegedSec claim of controlling satellite receivers/ICS monitoring accounts; claim only"
# slug: (downtime, core_halt, ransomware, entity_level, note)
CODES = {
    "008029ce7244ad4b": ("unknown", "N", "N", "issuer", MV),
    "049345fe966a9653": ("unknown", "U", "Y", "issuer", "BlackCat ransomware claim only"),
    "13ff1fc22c92e78b": ("unknown", "U", "Y", "issuer", "listed among Snatch ransomware victims; no operations info"),
    "16cb8105ce19294b": ("unknown", "N", "N", "issuer", "data breach notice after malware infection; data only"),
    "175ad6b74477e179": ("unknown", "U", "Y", "issuer", "ransomware forcing system shutdown; operations impact not stated (cf. 2024 'shut down some systems' U)"),
    "1cc28ddf5e4c9190": ("unknown", "U", "N", "subsidiary", "Alliance Healthcare (Spain) hit with cyber attack; no detail; COR subsidiary"),
    "2ab63cbd7e95ce85": ("unknown", "U", "N", "issuer", "DDoS targets Diablo developer's servers; outage extent not stated (cf. 2024 GTA Online U)"),
    "2f6eacbc75e36a65": ("unknown", "Y", "Y", "issuer", "main website, online reservations, in-casino ATMs, slot machines, card machines impacted"),
    "2fb965525de99e29": ("unknown", "U", "N", "issuer", SIEGED),
    "3011ac074d180fa9": ("unknown", "U", "Y", "issuer", "'Network Outage Update' after ransomware; outage scope not stated"),
    "3258641c64c02739": ("unknown", "N", "N", "issuer", MV),
    "33afc655a78c2d61": ("unknown", "N", "Y", "issuer", "Clop ransomware leak-site listing via MOVEit; data theft only"),
    "367d13afbcc36baf": ("unknown", "U", "Y", "subsidiary", "alleged BlackCat ransomware attack, company denied; Ring is AMZN subsidiary"),
    "3a9bd997dfac9718": ("unknown", "U", "Y", "issuer", "responding to cyberattack after ALPHV ransomware listing; no operations info"),
    "3af30175e5397677": ("unknown", "U", "Y", "issuer", "network breached, multiple systems accessed, possible ransomware; operations not stated"),
    "3d0ca4383a0e7413": ("unknown", "Y", "N", "issuer", "'Spotify is down' (service outage); Anonymous Sudan claim"),
    "3d922f167e60b031": ("unknown", "N", "N", "issuer", "DDoS on website only"),
    "3dd7baac520224c2": ("unknown", "U", "N", "issuer", SIEGED),
    "3f949166af9eb90c": ("unknown", "N", "Y", "issuer", "paid ransom to avoid leak of stolen customer data; no operations disruption stated"),
    "518421949102cddc": ("unknown", "U", "Y", "issuer", "investigating Dunghill ransomware leak-site claim; claim only"),
    "5352fc84632d7ab9": ("unknown", "N", "N", "subsidiary", "non-availability of certain applications and systems (partial); Infosys McCamish is INFY subsidiary"),
    "572460d9dad68e0b": ("unknown", "U", "N", "subsidiary", "series of Outlook.com outages; single product of MSFT; extent unclear (cf. 2024 Azure U)"),
    "583aacfa27e38b74": ("unknown", "U", "Y", "issuer", "assessing LockBit ransomware data-theft claim; claim only"),
    "5f6c1df4651a46d8": ("unknown", "U", "Y", "subsidiary", "investigating LockBit ransomware data-theft claim; Sirius Federal is small CDW-G subsidiary"),
    "6241960a22e2a3d0": ("unknown", "Y", "N", "subsidiary", "mobile and data services impacted for 25M subscribers; Kyivstar is VEON subsidiary"),
    "6bee311ad5dde262": ("unknown", "Y", "N", "issuer", "shut down IT systems incl. online payment portal (cf. 2024 online loan payments Y)"),
    "73732dd839ed2d8d": ("unknown", "N", "N", "issuer", MV),
    "74f627d4fffb6555": ("unknown", "N", "Y", "issuer", "Clop ransomware gang claims MOVEit data theft; data only"),
    "76e77b34f1d72958": ("unknown", "U", "Y", "issuer", "Black Basta ransomware, 'reportedly impacting business operations'; extent unclear"),
    "77cf2115a9139d4c": ("unknown", "N", "Y", "issuer", "Clop ransomware MOVEit victim list; data only"),
    "78471e416dfb54e3": ("unknown", "N", "Y", "issuer", "Clop ransomware GoAnywhere victim list; data only"),
    "7870d2cb665daa1b": ("unknown", "N", "N", "issuer", "TheSnake leaks database; data only"),
    "7ba643182bebf41e": ("unknown", "N", "N", "issuer", "website taken down by Anonymous Sudan; website only"),
    "83278e66a914762d": ("unknown", "U", "Y", "issuer", "discloses ransomware attack; no operations info; Progressive Leasing is PRG's main operating subsidiary"),
    "85e2605428e8c4f7": ("unknown", "N", "Y", "issuer", "Clop ransomware leak-site listing via MOVEit; data theft only"),
    "9c4da77aa07191cd": ("unknown", "U", "Y", "issuer", "ransomware degrading services for some enterprise customers; partial, extent unclear"),
    "9e78197211c8e363": ("unknown", "U", "Y", "issuer", "cyber attack, ALPHV ransomware claim; no operations info"),
    "aaece684c87e89d1": ("unknown", "U", "Y", "issuer", "Daixin ransomware attack; no operations info"),
    "ab4c95c441148540": ("unknown", "U", "Y", "issuer", "ransomware impacting some systems, business operations and customer portals; 'some', extent unclear"),
    "ac54d2aed30c0924": ("unknown", "U", "N", "issuer", "hit by DDoS, Anonymous Sudan claim; impact not stated"),
    "add43e888d746788": ("unknown", "U", "Y", "issuer", "disrupted some of its business operations; ALPHV ransomware claim"),
    "af9776b9980fa616": ("unknown", "U", "N", "subsidiary", SIEGED + "; Shell Oil Company is US subsidiary of SHEL"),
    "b342457c15efcfb1": ("unknown", "Y", "N", "subsidiary", "disrupted operations at local news outlets, journalists unable to file stories, website outages; Newsquest is GCI subsidiary"),
    "b500bd7d5ce4619d": ("unknown", "U", "Y", "subsidiary", "confirms cyberattack, Medusa ransomware; no operations info; TFS Europe & Africa is TM subsidiary"),
    "ba0b0d21cb7af994": ("unknown", "N", "N", "subsidiary", MV + "; Nuance is MSFT subsidiary"),
    "ba0b7920c49ea65b": ("unknown", "N", "N", "issuer", "listed by Cl0p as MOVEit data-breach victim; data only"),
    "bb31c204b71ab730": ("unknown", "N", "Y", "issuer", "Clop ransomware obtained some files via MOVEit; data only"),
    "bb3ca7e355a74e24": ("unknown", "U", "Y", "issuer", "looking into Snatch ransomware data-theft claim; claim only"),
    "be16ca2ba08eb39f": ("unknown", "U", "N", "issuer", SIEGED),
    "be394866a9788ad3": ("unknown", "U", "Y", "issuer", "second BlackCat ransomware attack; no operations info"),
    "c1a2de509931f34d": ("unknown", "N", "Y", "issuer", "disrupted 'portions' of IT systems (partial IT); LockBit ransomware claim"),
    "c27cabdbad9f5fba": ("unknown", "U", "Y", "issuer", "hacker offers files allegedly stolen by LockBit ransomware; claim only"),
    "cd81fbdac0dae724": ("unknown", "U", "Y", "issuer", "data breach notice after ransomware; operations not stated"),
    "d6ce96cd34bc20e7": ("unknown", "N", "Y", "issuer", "Play ransomware briefly accessed IT infrastructure, data compromised (cf. 2024 breached/data stolen N)"),
    "dd900d1da92c435b": ("unknown", "U", "N", "issuer", "forced to take all IT systems offline; operations impact not stated in description"),
    "e02ef9a26b95bda4": ("unknown", "N", "N", "issuer", MV),
    "e04c49f6e25028a2": ("unknown", "N", "N", "issuer", "unauthorized login, employee files stolen; data only"),
    "e1f882689130dbc9": ("unknown", "N", "N", "issuer", "developer-conference attendee data leaked; data only"),
    "e25ee55efe289956": ("unknown", "N", "Y", "issuer", "added to Clop ransomware victim list (GoAnywhere); data only"),
    "e964da358e2e5662": ("unknown", "U", "Y", "issuer", "ransomware encrypts many devices, impacting company's and subsidiaries' operations; core function not named"),
    "eaeb0ed9634e79d7": ("unknown", "N", "N", "issuer", "listed by Cl0p as MOVEit data-breach victim; data only"),
    "fa2996123e223706": ("unknown", "U", "N", "issuer", "8-K: disruptions in its operations expected to continue; core function not named"),
    "fa79c150aac3cf77": ("unknown", "N", "Y", "subsidiary", "INC Ransom compromise, limited personal info exposed; XBS is XRX subsidiary"),
    "fb60041911741a09": ("unknown", "N", "N", "issuer", MV),
    "fec287faae657259": ("unknown", "Y", "Y", "issuer", "ransomware forces closure of 300 UK restaurants (sales stopped)"),
}


if __name__ == "__main__":
    write_codes(2023, CODES)
