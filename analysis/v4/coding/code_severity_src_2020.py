"""Phase 7 f（A2）：2020 年營運影響事件的補充嚴重度編碼，依首次來源原文（規則見 severity_rules_supplement.md）。

    python analysis/v4/coding/code_severity_src_2020.py → severity_src_2020.csv、severity_src_2020.sha256

url 寫 D 表示沿用 review/dates_2020.csv 的 first_source_url。只用公開後約兩週內的描述；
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
UNK = ("U", "unknown", D, "attack confirmed or reported; extent of operations impact not stated or not verified")
# slug: (core_halt_src, downtime_src, src_url, src_note)
SRC = {
    "038af1ca0470f7d4": CLAIM,
    "09298b001dda197a": ("U", "unknown", D, "systems shut down after Ryuk; production impact not verified"),
    "0e1ce57217b63cf5": ("N", "unknown", D, "IT network offline across facilities; patient care continued with backup and offline processes"),
    "17143b7e0528ff1f": ("N", "unknown", D, "some IT systems taken down; partial IT"),
    "1a1c575555ca32cd": ("N", "unknown", D, "account takeover via internal tools; verified accounts briefly restricted; platform ran"),
    "1b8525e2db3d5c41": CLAIM,
    "205b5fe917449443": ("U", "unknown", D, "DDoS extortion report; company impact not stated"),
    "24dcbe3a946e04ec": CLAIM,
    "25768ea964b708dd": ("U", "unknown", D, "Calcalist: ransom paid; company neither confirmed nor denied"),
    "263646b3a5b7735e": ("N", "unknown", D, "BEC fraud loss; operations unaffected"),
    "2813534ddfcf85ac": UNK,
    "33d158f683731cb5": ("N", "unknown", D, "artist profile pages defaced; service ran"),
    "4055a5f050d4e7c0": ("U", "unknown", D, "Maze claim; Conduent: interruption to some systems; extent unclear"),
    "40801a01c7feefa7": ("U", "unknown", D, "8-K: systems taken offline as precaution; business impact not stated"),
    "45421bad3fc610df": UNK,
    "4858180fd9096e21": CLAIM,
    "4c06a188015d3751": ("N", "unknown", D, "data exfiltration notice; data only"),
    "5fb7628d5686da27": ("U", "unknown", D, "Maze claim; internal memo confirms; cloud and email outages; extent unclear"),
    "61bb100cfa3059a5": ("N", "unknown", D, "Cloudflare blog: attack mitigated automatically"),
    "637732ede666486d": ("N", "unknown", D, "attack detected before encryption; some files stolen"),
    "64306c33e5670568": ("U", "unknown", D, "8-K: ransomware disclosed; extent of operations impact not verified"),
    "6604610efb22d04c": ("U", "unknown", D, "ransomware disclosed in filing; operations not stated"),
    "660595497f9e2763": ("N", "unknown", D, "customer domain records hijacked; registrar operations continued"),
    "6f4510b8d1162922": CLAIM,
    "6f929c37777c4eef": ("U", "unknown", D, "DDoS amplification degrading some customers' ADC; partial"),
    "73b9b88d42a20752": ("N", "unknown", D, "club statement: critical systems secure, matchday continued"),
    "7e4f3a662f85bde1": UNK,
    "836979c797110170": ("U", "unknown", D, "Krebs: corporate network hit; some customer services disrupted; partial"),
    "83d27cfc91488459": ("U", "unknown", D, "DDoS on newspaper; scope not stated"),
    "852e90111f49b295": ("U", "unknown", D, "Orange confirms attack on business services unit; customer data exposed; operations not stated"),
    "89243f6e385cbeb8": ("U", "unknown", D, "DDoS causing game lag; extent unclear"),
    "8d551993c484abae": ("U", "unknown", D, "DDoS causing game server issues; extent unclear"),
    "8d61cb7cd910e836": ("U", "unknown", D, "10-Q: some business functions temporarily impacted; partial"),
    "8ed55ffa09379235": ("U", "unknown", D, "Cognizant: service disruption for some clients; partial"),
    "928149e3a8248ae8": CLAIM,
    "96b6d5c32d066d7f": ("U", "unknown", D, "DDoS extortion report; company impact not stated"),
    "9e18cebb857315b2": ("N", "unknown", D, "breach notice: some systems encrypted; partial IT"),
    "9f5d0730f219b650": ("U", "unknown", D, "internal network infected; customer service impact not verified"),
    "a50e9b4eb4f128ae": ("N", "unknown", D, "Equinix: data centers and service offerings remain fully operational"),
    "a6c7496f8aee3904": UNK,
    "a8574193c3fedfe6": ("U", "unknown", D, "notification letters on data theft; operations not stated"),
    "a8fc02f9e0ab9a92": ("U", "unknown", D, "8-K: portion of one brand's IT systems encrypted; operations not stated"),
    "a98b7e5f4cf15676": ("U", "unknown", D, "IT on ships and shore affected; some cruises cancelled; partial"),
    "b3a37e4128b17b43": ("N", "unknown", D, "Tyler: internal network and phones affected; client-hosted systems not affected"),
    "b7961fd01b5d77ef": ("N", "unknown", D, "Blackbaud: encryption prevented; copy of data removed; data only"),
    "b94ce6d71e5292d7": ("U", "unknown", D, "systems taken offline, shipment delays reported; extent unclear"),
    "ba07a216101766dd": ("Y", "unknown", D, "customer and financial services disrupted; production halted at several plants"),
    "bccdc624c47d0cea": UNK,
    "c92e360da2d0f360": ("Y", "2to7d", D, "Connect, flyGarmin, call centers and production down from 07-23; restoration began 07-27"),
    "d191dc508cd5c23c": ("U", "unknown", D, "DOJ: former engineer deleted Webex Teams VMs in 2018; outage for 16k accounts"),
    "d396cba7077c3491": ("U", "unknown", D, "Embraer: some systems isolated, operating in contingency mode; partial"),
    "dc5dc6b60ba20c52": ("U", "unknown", D, "Chubb investigating Maze claim; operations not stated"),
    "e0633e08ce66a68d": CLAIM,
    "f36d552be7cc4964": ("U", "unknown", D, "health plan notice of ransomware; operations not stated"),
}


def main():
    first = {r["slug"]: (r["first_source_url"] if r["first_source_url"].startswith("http") else "https://" + r["first_source_url"])
             for r in csv.DictReader(
        (HERE.parent / "review" / "dates_2020.csv").open(encoding="utf-8-sig"))}
    write_src(2020, {s: (c, d, first[s] if u == D else u, n) for s, (c, d, u, n) in SRC.items()})


if __name__ == "__main__":
    main()
