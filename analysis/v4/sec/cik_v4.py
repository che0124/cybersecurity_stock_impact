"""T7.6a：新期間（公開日 ≥ 2021-04-16）全部代號 → CIK。

    python analysis/v4/sec/cik_v4.py → sec/cik_v4.csv

先用 SEC company_tickers.json（現行代號）；不在其中的（已下市、改名或 2026 年被併購）用 MANUAL，
每筆都以 data.sec.gov/submissions 的公司名稱核對過。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sec_lib import get, in_period_events, submissions, write_csv  # noqa: E402

FORMS = ("8-K", "6-K", "10-Q", "10-K", "20-F", "40-F")

# 代號: (CIK, 說明)
MANUAL = {
    "ABB": (1091587, "ABB Ltd；ADS 2023 年自 NYSE 下市"),
    "ACOR": (1008848, "Acorda Therapeutics；2024 年破產下市"),
    "ARC": (1305168, "ARC Document Solutions；2024 年私有化"),
    "ATVI": (718877, "Activision Blizzard；2023 年被 MSFT 收購"),
    "BBBY": (886158, "Bed Bath & Beyond（現 20230930-DK-Butterfly-1）"),
    "BTM": (1901799, "Bitcoin Depot；與 main data/raw/events.csv 相同"),
    "COMM": (1517228, "CommScope Holding（現 Vistance Networks）"),
    "COOP": (933136, "Mr. Cooper Group；2025 年被 Rocket 併購"),
    "DOOO": (1748797, "BRP Inc.（加拿大，40-F/6-K）"),
    "EA": (712515, "Electronic Arts；與 main data/raw/events.csv 相同"),
    "GCI": (1579684, "Gannett（現 USA TODAY Co.）"),
    "HBI": (1359841, "Hanesbrands"),
    "HLX": (866829, "Helix Energy Solutions（EDGAR 現名 Hornbeck Offshore Services，同一 CIK）"),
    "IGT": (1619762, "International Game Technology PLC（現 Brightstar Lottery）"),
    "INFA": (1868778, "Informatica Inc.；2025 年被 Salesforce 收購"),
    "KLG": (1959348, "WK Kellogg Co"),
    "LEG": (58492, "Leggett & Platt"),
    "NXGN": (708818, "NextGen Healthcare；2023 年私有化"),
    "OPOF": (740971, "Old Point Financial"),
    "ROKU": (1428439, "Roku, Inc."),
    "SBGI": (912752, "Sinclair Broadcast Group；現行代號屬 2023 年新設的 Sinclair, Inc.（CIK 1971213），事件期間的申報在舊 CIK"),
    "SKYD": (813828, "Paramount Global；現行代號屬 2025 年起的 Skydance Corp，2023 年事件在 Paramount Global"),
    "SUPN": (1356576, "Supernus Pharmaceuticals；company_tickers 對到 Supernus, Inc.（CIK 1625297，2023 年起申報）"),
    "RRD": (29669, "R.R. Donnelley & Sons；2022 年私有化"),
    "TWTR": (1418091, "Twitter；2022 年私有化"),
    "VRE": (924901, "Veris Residential, Inc."),
    "ZEN": (1463172, "Zendesk；2022 年私有化"),
}


def main():
    tk = {}
    for v in get("https://www.sec.gov/files/company_tickers.json").values():
        tk.setdefault(v["ticker"].upper(), (v["cik_str"], v["title"]))
    out = []
    for s in sorted({r["symbol"] for _, r in in_period_events()}):
        if s in MANUAL:
            cik, note = MANUAL[s]
            src = "manual"
        else:
            cik, note = tk.get(s) or tk[s.replace(".", "-")]
            src = "company_tickers"
        name = get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")["name"]
        # 涵蓋檢查：該 CIK 的定期／即時申報需涵蓋事件期間，否則多半是代號被新實體沿用
        _, rows = submissions(cik)
        fil = sorted(r["filingDate"] for r in rows if r["form"].replace("/A", "") in FORMS)
        ds = [r["announcement_date"] for _, r in in_period_events() if r["symbol"] == s]
        if not fil or fil[0] > min(ds) or fil[-1] < max(ds):
            print("涵蓋警告:", s, cik, name, "事件", min(ds), max(ds), "申報", fil[:1], fil[-1:])
        out.append({"symbol": s, "cik": int(cik), "edgar_name": name, "source": src, "note": note if src == "manual" else ""})
    write_csv(HERE / "cik_v4.csv", out)
    print(len(out), "symbols;", sum(o["source"] == "manual" for o in out), "manual")


if __name__ == "__main__":
    main()
