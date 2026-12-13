"""Phase 7 f：2020 年營運影響事件的主嚴重度編碼（依 v3 `coding/severity_rules.md`；只看工作表，不看 CAR）。

    python analysis/v4/coding/code_severity_2020.py → severity_coded_2020.csv、severity_coded_2020.sha256

判例同 code_severity_2021.py；另：
- 「Nefilim malware」「demanding a Bitcoin payment」未出現 ransomware／ransom／extortion 字樣者，ransomware 編 N。
- 帳號劫持（Twitter、Spotify 藝人頁）、BEC 詐騙、資料外洩編 N；只寫部分系統加密編 N（部分 IT）。
- description 亂碼（GEO、CSCO）無法判讀者編 U。
單一編碼者（Claude）。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from code_lib import write_codes  # noqa: E402

UY = ("unknown", "U", "Y", "issuer", "ransomware; operations not stated")
# slug: (downtime, core_halt, ransomware, entity_level, note)
CODES = {
    "038af1ca0470f7d4": ("unknown", "U", "Y", "subsidiary", "Pay2Key ransomware; operations not stated; Habana is INTC subsidiary"),
    "09298b001dda197a": UY,
    "0e1ce57217b63cf5": ("unknown", "Y", "N", "issuer", "shut down systems at healthcare facilities around the US"),
    "17143b7e0528ff1f": ("unknown", "N", "Y", "issuer", "Ryuk took down some IT systems; partial IT"),
    "1a1c575555ca32cd": ("unknown", "N", "N", "issuer", "high-profile accounts hijacked for bitcoin scam; not operations"),
    "1b8525e2db3d5c41": ("unknown", "U", "Y", "issuer", "Maze leak-site listing; claim only"),
    "205b5fe917449443": ("unknown", "U", "N", "issuer", "DDoS with bitcoin demand; target scope not stated"),
    "24dcbe3a946e04ec": UY,
    "25768ea964b708dd": ("unknown", "U", "Y", "issuer", "ransomware, ransom paid; operations not stated"),
    "263646b3a5b7735e": ("unknown", "N", "N", "issuer", "BEC scam loss; not operations"),
    "2813534ddfcf85ac": UY,
    "33d158f683731cb5": ("unknown", "N", "N", "issuer", "artist pages hijacked; not operations"),
    "4055a5f050d4e7c0": ("unknown", "U", "Y", "issuer", "Maze claim of encryption and theft; operations not stated"),
    "40801a01c7feefa7": UY,
    "45421bad3fc610df": ("unknown", "U", "Y", "issuer", "ransomware disrupting operations; extent not stated"),
    "4858180fd9096e21": UY,
    "4c06a188015d3751": ("unknown", "N", "Y", "issuer", "DoppelPaymer posted stolen data; data only"),
    "5fb7628d5686da27": ("unknown", "U", "Y", "issuer", "ransomware and 10TB data theft; operations not stated"),
    "61bb100cfa3059a5": ("unknown", "N", "N", "issuer", "DDoS detected and mitigated; no impact"),
    "637732ede666486d": ("unknown", "N", "N", "issuer", "attack detected, some files stolen; data only"),
    "64306c33e5670568": UY,
    "6604610efb22d04c": ("unknown", "U", "N", "issuer", "description garbled; cannot read"),
    "660595497f9e2763": ("unknown", "N", "N", "issuer", "employee phished, customer DNS records modified; not core halt"),
    "6f4510b8d1162922": ("unknown", "N", "Y", "issuer", "Nefilim ransomware operators leaked data; data only"),
    "6f929c37777c4eef": ("unknown", "U", "N", "issuer", "DDoS affecting ADC appliances; extent not stated"),
    "73b9b88d42a20752": ("unknown", "U", "Y", "issuer", "ransomware with data access; operations not stated"),
    "7e4f3a662f85bde1": UY,
    "836979c797110170": ("unknown", "U", "Y", "issuer", "ProLock disrupts some operations; partial"),
    "83d27cfc91488459": ("unknown", "U", "N", "subsidiary", "newspaper hit by DDoS; target scope not stated; The National is GCI unit"),
    "852e90111f49b295": ("unknown", "U", "Y", "issuer", "ransomware via business solutions division; operations not stated"),
    "89243f6e385cbeb8": ("unknown", "U", "N", "issuer", "DDoS on EA Sports; scope not stated"),
    "8d551993c484abae": ("unknown", "U", "N", "subsidiary", "DDoS on Blizzard; scope not stated; Blizzard is ATVI subsidiary"),
    "8d61cb7cd910e836": ("unknown", "U", "Y", "issuer", "ransomware impacted some business functions; partial"),
    "8ed55ffa09379235": UY,
    "928149e3a8248ae8": ("unknown", "N", "N", "issuer", "Nefilim malware actors claim data theft; data only"),
    "96b6d5c32d066d7f": ("unknown", "U", "N", "issuer", "DDoS with bitcoin demand; target scope not stated"),
    "9e18cebb857315b2": ("unknown", "N", "Y", "issuer", "some computing systems encrypted by Maze; partial IT"),
    "9f5d0730f219b650": ("unknown", "U", "Y", "issuer", "REvil infected internal network, ransom demand; operations not stated"),
    "a50e9b4eb4f128ae": UY,
    "a6c7496f8aee3904": UY,
    "a8574193c3fedfe6": ("unknown", "U", "Y", "issuer", "ransomware with personal data theft; operations not stated"),
    "a8fc02f9e0ab9a92": ("unknown", "U", "Y", "issuer", "ransomware at one brand; operations not stated"),
    "a98b7e5f4cf15676": ("unknown", "U", "Y", "subsidiary", "DoppelPaymer ransomware, some cruises cancelled; partial; AIDA is CCL brand"),
    "b3a37e4128b17b43": UY,
    "b7961fd01b5d77ef": UY,
    "b94ce6d71e5292d7": UY,
    "ba07a216101766dd": ("unknown", "U", "Y", "issuer", "networks affected by reported SNAKE ransomware; operations not stated"),
    "bccdc624c47d0cea": UY,
    "c92e360da2d0f360": UY,
    "d191dc508cd5c23c": ("unknown", "U", "N", "issuer", "former employee accessed cloud infrastructure; description garbled"),
    "d396cba7077c3491": ("unknown", "U", "Y", "issuer", "RansomExx attack and data leak; operations not stated"),
    "dc5dc6b60ba20c52": UY,
    "e0633e08ce66a68d": ("unknown", "U", "Y", "subsidiary", "DarkSide ransomware; Brookfield Residential is BN subsidiary"),
    "f36d552be7cc4964": UY,
}

if __name__ == "__main__":
    write_codes(2020, CODES)
