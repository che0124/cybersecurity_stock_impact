"""T4.1：2024 年營運影響事件的嚴重度編碼（依 v3 `coding/severity_rules.md`；只看工作表，不看 CAR）。

    python analysis/v4/coding/code_severity_2024.py → severity_coded_2024.csv、severity_coded_2024.sha256

2024 年 UMD 的 magnitude/duration/scope 全為 NA，因此只依 description 編碼；
downtime 幾乎都只能編 unknown，這是與 main 期間（有 duration 欄）的可比性限制。
校準：沿用 v3 的判例：「some operations impacted」編 U、只有勒索軟體宣稱編 U、
單一品牌或另有名稱的子公司編 subsidiary（例如 v3 的 Apex Legends、HBO Max）。
單一編碼者（Claude）。
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import sha256, write_csv  # noqa: E402

# slug: (downtime, core_halt, ransomware, entity_level, note)
CODES = {
    "0125ec0cf911480e": ("unknown", "N", "Y", "issuer", "ransomware disrupted some business applications; no core-operation stop stated"),
    "1acd03b3cc43b17d": ("unknown", "U", "Y", "issuer", "cyberattack disclosed to SEC; Black Basta ransomware claim; no operations info"),
    "1ec82dfa8d6f49f2": ("unknown", "U", "N", "subsidiary", "ALGS NA finals postponed after players hacked mid-match; single EA game title (cf. v3 Apex Legends)"),
    "30c1075d1ebae750": ("unknown", "Y", "Y", "issuer", "operations disrupted across multiple manufacturing facilities; Play ransomware leak"),
    "3ef3fa8bc9da328f": ("unknown", "Y", "Y", "subsidiary", "Optum forced to shut down IT systems and various services; ALPHV ransomware; Change Healthcare is UNH subsidiary"),
    "407vbtd76iuqapmf": ("unknown", "U", "N", "issuer", "cyberattack impacted some of the company's operations; extent unclear"),
    "5a80950fdbdb7136": ("unknown", "U", "N", "issuer", "forced to shut down some of its systems; operations impact not stated"),
    "61c7225a649e1679": ("unknown", "N", "N", "subsidiary", "Microsoft India X account hijacked for crypto scam; regional social account, not operations (cf. v3 HBO Max)"),
    "662ef9b5faa142c0": ("unknown", "U", "Y", "issuer", "INC ransomware attack; no operations info"),
    "68fq0lbflpd3xd7i": ("unknown", "U", "Y", "issuer", "ransomware disrupted its operations, some systems offline; core function not named"),
    "6966cd5353e6b418": ("unknown", "N", "N", "subsidiary", "ex-employee altered menu system content; not operations; Walt Disney World is a DIS property"),
    "8be33c46a7e35fdd": ("unknown", "N", "Y", "issuer", "network breached, employee data stolen before attackers blocked; ALPHV ransomware claim"),
    "8c45974a39dcdf2c": ("unknown", "U", "N", "subsidiary", "DDoS on GTA Online after update; outage extent not stated; Rockstar Games is TTWO label"),
    "90c7341dc609975e": ("unknown", "N", "Y", "issuer", "IT team turned to backup systems; RansomHub extortion claim (3 TB leak threat)"),
    "a3ekep0jpej3ucil": ("le1d", "U", "N", "issuer", "eight hour outage of Azure portal and some M365/Purview services; partial service set"),
    "ba841c54e6ff54cf": ("unknown", "N", "N", "issuer", "official X accounts hijacked to push wallet drainer; not operations"),
    "c0140040b52767e0": ("unknown", "N", "Y", "issuer", "shut down some IT systems after ransomware; core-operation stop not stated in description"),
    "d0ceea31d8a62d2e": ("unknown", "U", "Y", "issuer", "confirms ransomware after Slug claim; no operations info"),
    "df2aced715b9ac9d": ("unknown", "U", "N", "issuer", "cut off a portion of its business in Canada; partial, extent unclear"),
    "e1b4cfa27d985630": ("unknown", "U", "N", "issuer", "forced to shut down some of its systems; operations impact not stated"),
    "e480ca428434b678": ("unknown", "N", "N", "issuer", "official Instagram page hijacked to promote memecoin; not operations"),
    "e73bd8976aa08b4f": ("unknown", "Y", "Y", "issuer", "ransomware, IT systems offline preventing online loan payments (customer service halted)"),
    "qf8egti63g4ajcwi": ("unknown", "Y", "N", "issuer", "cyberattack caused massive disruptions to operations, systems offline"),
    # wikidata_hist 補入（2026-12-12）
    "b1dea3184b2a8dfc": ("unknown", "U", "Y", "subsidiary", "confirms cyberattack this summer; RansomHub ransomware claim; no operations info; Sibanye-Stillwater subsidiary"),
    "d69245468fac2232": ("unknown", "N", "Y", "issuer", "ransomware caused disruptions and limited access to certain systems; core-operation stop not stated"),
}


def main():
    sheet = list(csv.DictReader((HERE / "severity_sheet_blind_2024.csv").open(encoding="utf-8-sig")))
    assert {r["source_slug"] for r in sheet} == set(CODES), "編碼與工作表不一致"
    out = [{"source_slug": s, "downtime": d, "core_halt": c, "ransomware": rw, "entity_level": e, "note": n}
           for s, (d, c, rw, e, n) in sorted(CODES.items())]
    for o in out:
        assert o["downtime"] in {"le1d", "2to7d", "gt7d", "unknown"}
        assert o["core_halt"] in {"Y", "N", "U"} and o["ransomware"] in {"Y", "N"}
        assert o["entity_level"] in {"issuer", "subsidiary"}
    dest = HERE / "severity_coded_2024.csv"
    write_csv(dest, out)
    digest = sha256(dest)
    (HERE / "severity_coded_2024.sha256").write_text(f"{digest}  severity_coded_2024.csv\n", encoding="utf-8")
    from collections import Counter
    print(f"{len(out)} coded  sha256={digest}")
    for k in ("downtime", "core_halt", "ransomware", "entity_level"):
        print(k, dict(Counter(o[k] for o in out)))
    print("issuer & core_halt=Y:", sum(o["entity_level"] == "issuer" and o["core_halt"] == "Y" for o in out))


if __name__ == "__main__":
    main()
