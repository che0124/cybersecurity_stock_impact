"""Phase 7 f：2022 年營運影響事件的主嚴重度編碼（依 v3 `coding/severity_rules.md`；只看工作表，不看 CAR）。

    python analysis/v4/coding/code_severity_2022.py → severity_coded_2022.csv、severity_coded_2022.sha256

判例同 code_severity_2023.py；另：DDoS 宣稱只寫官網者編 N，未寫目標範圍者編 U；
Lapsus$「data extortion」依 ransomware 規則的「勒索」編 Y。單一編碼者（Claude）。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from code_lib import write_codes  # noqa: E402

# slug: (downtime, core_halt, ransomware, entity_level, note)
CODES = {
    "03fe076ef70686f2": ("unknown", "U", "N", "subsidiary", "NoName DDoS claim on website and self-service; Kyivstar is VEON subsidiary"),
    "238545c29b25da17": ("unknown", "U", "N", "issuer", "NoName DDoS claim; target scope not stated"),
    "277912eef48667fc": ("unknown", "N", "N", "subsidiary", "Disneyland Facebook/Instagram accounts hijacked; not operations"),
    "3633e8887ae68588": ("unknown", "U", "Y", "issuer", "RansomHouse claim of data theft and encryption; claim only"),
    "382e2c3005de8a7e": ("unknown", "U", "N", "issuer", "Killnet DDoS claim; target scope not stated"),
    "40df0a4496e30ec1": ("unknown", "U", "Y", "issuer", "investigating Stormous ransomware data-theft claim; claim only"),
    "42125f015bd81d8a": ("unknown", "U", "Y", "issuer", "10-Q discloses ransomware attack; operations not stated in description"),
    "506f1c36363d0e22": ("unknown", "N", "N", "issuer", "security breach exposing ~1,933 individuals; data only"),
    "5bc0b41c6e104aa8": ("unknown", "U", "N", "issuer", "Killnet DDoS claim against servers; impact not stated"),
    "654945e0dd26f0f7": ("unknown", "Y", "Y", "issuer", "ransomware shut down most worldwide operations"),
    "6bae8871a3d4350b": ("unknown", "Y", "N", "issuer", "satellite internet connections disrupted (KA-SAT service)"),
    "6c2f7ce10aaad971": ("unknown", "Y", "N", "issuer", "World Cup streaming outage caused by cyberattack (core service)"),
    "6e55f2b5d7d219ed": ("unknown", "U", "Y", "issuer", "data on servers accessed and encrypted; operations not stated"),
    "7d87775d56177c20": ("unknown", "U", "Y", "subsidiary", "likely ransomware causing some flight disruptions; partial; Jeppesen is BA subsidiary"),
    "89f3fe1f19c03d01": ("unknown", "N", "Y", "issuer", "Lapsus$ data extortion leak of credentials and source code; data only"),
    "96235c09b6e7d736": ("unknown", "U", "Y", "issuer", "ransomware locked up servers; operations not stated"),
    "9c6dfd2d07073832": ("unknown", "N", "Y", "subsidiary", "data breach after Black Basta ransomware claim; Elbit America is ESLT subsidiary"),
    "a9406efec70a883e": ("unknown", "N", "N", "subsidiary", "customer accounts hijacked bypassing 2FA; not operations; Xfinity is CMCSA brand"),
    "b27fccc8e979db2b": ("unknown", "Y", "Y", "issuer", "ransomware impacting production facilities (cf. 2024 MCHP manufacturing Y)"),
    "b2a776a506d1eb9c": ("unknown", "U", "Y", "issuer", "Black Basta leak-site data samples; claim only"),
    "b3736d24801d8eca": ("unknown", "N", "N", "issuer", "Mirai DDoS claim on support webpage only"),
    "b5302436f806a3d7": ("unknown", "U", "Y", "issuer", "data breach after ransomware attack; operations not stated"),
    "be5d5551300b862b": ("unknown", "Y", "Y", "issuer", "ransomware forces company to suspend operations temporarily"),
    "c6cc63ae80875639": ("unknown", "U", "Y", "issuer", "Snatch leak-site claim; claim only"),
    "cb4b54f9be66d206": ("unknown", "U", "N", "issuer", "KillNet DDoS claim against a US bank; impact not stated"),
    "d011cbd237f31f50": ("unknown", "U", "N", "issuer", "suspended access to impacted IT applications; temporary disruption to certain acute care operations (partial)"),
    "d3b26135ce9b1207": ("unknown", "U", "Y", "issuer", "apparent ransomware attack; operations not stated"),
    "d598cd7a4c117543": ("unknown", "U", "N", "subsidiary", "ticketing issues attributed to bots overloading website; extent unclear; Ticketmaster is LYV subsidiary"),
    "db2b502218948d17": ("unknown", "U", "Y", "issuer", "Conti ransomware leaks files; operations not stated"),
    "df3cb17736425c0f": ("unknown", "N", "Y", "issuer", "discloses two past data breaches, one possibly ransomware; data only"),
    "f2e15a04f4ee620f": ("unknown", "Y", "N", "subsidiary", "4G and 5G connectivity interrupted for all customers; Vodafone Portugal is VOD subsidiary"),
    "f2f20aad0562bbbc": ("unknown", "N", "N", "issuer", "Killnet DDoS claim on website only"),
    "f8194492eabdbe04": ("unknown", "U", "Y", "issuer", "cyber attack, BlackCat ransomware claim; operations not stated"),
    "f848d8d82bfe34fb": ("unknown", "N", "N", "subsidiary", "website and Twitter used for offensive headlines by insider; not operations; NY Post is NWSA unit"),
}


if __name__ == "__main__":
    write_codes(2022, CODES)
