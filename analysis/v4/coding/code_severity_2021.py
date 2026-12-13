"""Phase 7 f：2021 年營運影響事件的主嚴重度編碼（依 v3 `coding/severity_rules.md`；只看工作表，不看 CAR）。

    python analysis/v4/coding/code_severity_2021.py → severity_coded_2021.csv、severity_coded_2021.sha256

判例同 code_severity_2022.py；另：只寫「列於 DarkSide 洩漏站」而未寫 ransomware／ransom／extortion 者，
ransomware 編 N（同「只寫 Cl0p gang」）。單一編碼者（Claude）。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from code_lib import write_codes  # noqa: E402

# slug: (downtime, core_halt, ransomware, entity_level, note)
CODES = {
    "0be6edb78c673477": ("unknown", "U", "N", "subsidiary", "allegedly hit by cyber attack; impact not stated; Omnicom Media Group is OMC unit"),
    "12f804876004fb14": ("unknown", "N", "N", "issuer", "data breach notice after malware incident; data only"),
    "1383b1a6fbfd8dbc": ("unknown", "N", "N", "issuer", "data breach notice; listed on DarkSide leak site (ransomware word absent)"),
    "17f9ed69be3d6312": ("unknown", "U", "Y", "issuer", "discloses ransomware attack; operations not stated"),
    "1c0da608d111ca0c": ("unknown", "N", "N", "issuer", "hackers claim CyberArk access and password exfiltration; data only"),
    "1e1cd5e4dc73d503": ("unknown", "U", "Y", "issuer", "apparent ransomware attack; operations not stated in description"),
    "20aafee385b2a42a": ("unknown", "U", "Y", "issuer", "ransomware attack and claimed 6TB data theft; operations not stated"),
    "255f15fb51e76a56": ("unknown", "N", "N", "issuer", "some IT systems disrupted by malware; partial IT"),
    "4c0769fad76543a5": ("unknown", "Y", "Y", "issuer", "ransomware halts production at all manufacturing sites"),
    "5a03a5e0f2db7d88": ("unknown", "U", "Y", "issuer", "attacked by Nefilim ransomware actors; claim, operations not stated"),
    "6546b89c569ac59e": ("unknown", "U", "Y", "issuer", "Conti ransomware attack; operations not stated"),
    "760694b78e6d458e": ("unknown", "U", "Y", "issuer", "victim of ransomware attack; operations not stated"),
    "7ed7005d351017c2": ("unknown", "U", "Y", "issuer", "Nefilim ransomware gang attack; operations not stated"),
    "80a6111a0d8f94a1": ("unknown", "U", "Y", "subsidiary", "DarkSide ransomware attack; CompuCom is ODP subsidiary"),
    "80df95583e88092a": ("unknown", "U", "Y", "issuer", "ransomware attack compromising customer data; operations not stated"),
    "9267a24b0bec8945": ("unknown", "U", "Y", "issuer", "hit with Ragnar Locker ransomware; operations not stated"),
    "98f452e404989124": ("unknown", "U", "Y", "issuer", "Phoenix CryptoLocker ransomware attack; operations not stated"),
    "a29901c14159fe98": ("unknown", "U", "Y", "issuer", "Hive ransomware and 1.5TB exfiltration; operations not stated"),
    "b3093bf782702b39": ("unknown", "U", "Y", "issuer", "ransomware impacting parts of operational and IT systems; partial"),
    "b82a35f5fd366da4": ("unknown", "N", "Y", "issuer", "data breach after Conti ransomware gang leak; data only"),
    "f98b8839bdff45ab": ("unknown", "Y", "Y", "issuer", "Macaw Locker ransomware severely interrupting operations"),
}

if __name__ == "__main__":
    write_codes(2021, CODES)
