"""T7.9：以 T7.8 的同一套規則修正 main 192 筆的控制變數（規則見 docs/tasks_v4.md T7.9a）。

    python analysis/v4/controls/controls_main_v4.py → controls/controls_main_v4.csv

data/raw/events.csv 只讀不改。finance_basis 有人工註記的列保留 main 的股數與權益，只做分割還原。
不計算任何報酬。
"""
import csv
import re
from bisect import bisect_left
from collections import Counter
from math import log
from urllib.parse import unquote

from controls_supp_v4 import HERE, ROOT, close_usd, sec_lib, split_factor, supplement, write_csv

SKIP = {"merger_recapitalization_pending", "not_applicable_outside_study_period"}  # 保留 main 的判定


def price_symbol(row):
    m = re.search(r"/chart/([^?]+)\?|/quote/([^/]+)/", row["finance_price_url"])
    return unquote(m.group(1) or m.group(2)) if m else row["symbol"].replace(".", "-")


def main():
    ua = sec_lib.agent()
    days = sorted(r["date"] for r in csv.DictReader((ROOT / "data" / "prices.csv").open(encoding="utf-8-sig"))
                  if r["symbol"] == "SPY")
    out = []
    for e in csv.DictReader((ROOT / "data/raw/events.csv").open(encoding="utf-8-sig")):
        st, ad = e["finance_status"], e["announcement_date"]
        assert days[0] < ad <= days[-1], (e["symbol"], ad)
        previous = days[bisect_left(days, ad) - 1]
        r = {**e, "finance_status_detail": st, "price_symbol": price_symbol(e)}
        manual = bool(e["finance_basis"].strip())
        s = supplement({**r, "finance_status_detail": "estimated_proxy", "finance_shares_asof": ad,
                        "finance_equity_asof": ad} if manual or st in SKIP else r, previous, ua)
        sf = ""
        if st in SKIP:
            final = ("", "", f"missing_main_{st}")
        elif s["supp_ln_market_cap"] != "":
            final = (s["supp_ln_market_cap"], s["supp_pb"], f"supp_{s['supp_class']}")
        elif st == "estimated_proxy" or (manual and e["ln_market_cap_proxy"]):
            if "yahoo.com" in e["finance_price_url"]:
                sf = split_factor(r["price_symbol"], previous)
                src = "main" if sf == 1 else "main_split_adjusted"
                if sf != 1:
                    # main 的人工列可能已手動移除分割（如 UONE）：main 收盤價須等於 Yahoo 現行的調整後收盤價才乘回因子
                    adj, _ = close_usd(r["price_symbol"], e["finance_price_date"])
                    if abs(float(e["finance_close"]) / adj - 1) > 0.005:
                        sf, src = 1.0, "main_already_unadjusted"
            else:  # main 的收盤價來自 Stock Analysis 等（Yahoo 已下市），無法查分割，保留原值
                sf, src = 1.0, "main_split_unverified"
            final = (float(e["ln_market_cap_proxy"]) + log(sf), float(e["pb_proxy"]) * sf if e["pb_proxy"] else "", src)
        else:
            final = ("", "", "missing")
        out.append({"source_slug": e["source_slug"], "symbol": e["symbol"], "price_symbol": r["price_symbol"],
                    "event_type": e["event_type"], "analysis_status": e["analysis_status"], "announcement_date": ad,
                    "finance_status": st, "finance_basis_manual": int(manual), "ln_market_cap_main": e["ln_market_cap_proxy"],
                    "pb_main": e["pb_proxy"], **s, "main_split_factor": sf, "ln_market_cap_final": final[0],
                    "pb_final": final[1], "finance_final_source": final[2]})
    write_csv(HERE / "controls_main_v4.csv", out)
    print("rows:", len(out))
    print("supp_status:", Counter((o["supp_class"], o["supp_status"]) for o in out if o["supp_class"]))
    print("final source:", Counter(o["finance_final_source"] for o in out))
    print("cap 有值:", sum(o["ln_market_cap_final"] != "" for o in out), "pb 有值:", sum(o["pb_final"] != "" for o in out))


if __name__ == "__main__":
    main()
