"""T6.4a：由 output/summary_v4.json、events_car_v4.csv 與各階段檔案產生 output/summary_v4.md（報告只引用這個檔案的數字）。

    python analysis/v4/make_summary_v4.py
"""
import csv
import json
from collections import Counter
from pathlib import Path

V4 = Path(__file__).resolve().parent
OUT = V4 / "output"
YEARS = (2021, 2022, 2023, 2024)
SAMPLES = (("new", "新期間"), ("main", "main 期間"), ("pooled", "合併"))
RQS = (("RQ2a", "RQ2a 營運影響 − Exploitive（兩組排除財報重疊）"),
       ("RQ2b", "RQ2b 發行人核心停擺 − Exploitive（兩組排除財報重疊）"),
       ("RQ2c", "RQ2c 營運影響 − Exploitive（不排除）"),
       ("RQ2b_S", "RQ2b-S 依原文編碼的核心停擺 − Exploitive"))
ROBUST = {
    "drop_top1_abs_car": "拿掉絕對 CAR 最大的 1 筆", "drop_top2_abs_car": "拿掉絕對 CAR 最大的 2 筆",
    "drop_top3_abs_car": "拿掉絕對 CAR 最大的 3 筆", "next_session": "t0 順延一個交易日",
    "confirm_date": "改用證實日", "exclude_any_tagged_8k": "兩組排除任何指定 8-K",
    "a3_weighted": "A3 依年份加權 Exploitive（加權 OLS）",
    "Disruptive_vs_exploitive": "只用 Disruptive", "Mixed_vs_exploitive": "只用 Mixed",
}


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def f(x, d=2):
    return "—" if x is None else f"{x:+.{d}f}"


def p(x):
    return "—" if x is None else (f"{x:.2e}" if x < 0.001 else f"{x:.3f}")


def ci(v):
    return "—" if not v else f"[{v[0]:+.2f}, {v[1]:+.2f}]"


def model(c, key):
    m = c.get(key) or {}
    if "treat_coef_pp" not in m:
        return "—"
    return f"{f(m['treat_coef_pp'])} {ci(m['treat_ci95_pp'])} p={p(m['treat_p_two_sided'])} (n={m['n']})"


def flow():
    lines = ["## 樣本流程（新期間）", "",
             "| 抽樣框年份 | UMD 抽樣框 | 上市查核納入 | 凍結事件（A3 抽樣後） | t0 ≥ 2021-04-16 | 去重後 | 可估計 CAR |",
             "|---|---|---|---|---|---|---|"]
    t0 = read(V4 / "prices" / "t0_v4.csv")
    dropped = {r["source_slug"] for r in read(V4 / "merged_v4_dropped.csv")}
    car = {r["source_slug"]: r for r in read(OUT / "events_car_v4.csv") if r["period"] == "new"}
    tot = Counter()
    for y in YEARS:
        frame = len(read(V4 / "matching" / f"frame_{y}.csv"))
        listed = sum(r["included"] == "1" for r in read(V4 / "review" / f"listing_{y}.csv"))
        frozen = len(read(V4 / f"events_v4_{y}.csv"))
        kept = [r for r in t0 if r["year"] == str(y)]
        dedup = [r for r in kept if r["slug"] not in dropped]
        est = sum(bool(car[r["slug"]]["car_pp"]) for r in dedup)
        vals = (frame, listed, frozen, len(kept), len(dedup), est)
        tot.update(dict(zip("abcdef", vals)))
        lines.append(f"| {y} | " + " | ".join(map(str, vals)) + " |")
    lines.append("| 合計 | " + " | ".join(str(tot[k]) for k in "abcdef") + " |")
    lines += ["", "- 2024 年 Exploitive 未做 A3 抽樣（計畫第 7 節）；2020 年依 A4 整年不用。",
              "- 凍結事件依 UMD event_date 歸入抽樣框年份；t0 以首次公開日依 date_rule 計算，少數事件的 t0 落在下一年。", ""]
    return lines


def main():
    s = json.loads((OUT / "summary_v4.json").read_text(encoding="utf-8"))
    L = ["# v4 摘要（由 make_summary_v4.py 產生，請勿手動編輯）", "",
         f"- 方法：{s['inputs']['method']}",
         f"- 輸入：merged_v4.csv `{s['inputs']['merged_sha256']}`；prices_v4.csv `{s['inputs']['prices_v4_sha256']}`；"
         f"main data/raw/events.csv `{s['inputs']['main_events_sha256']}`", ""]
    L += flow()
    sm = s["sample"]
    L += ["## 可估計樣本", "", "| 樣本 | n | Exploitive | Disruptive | Mixed |", "|---|---|---|---|---|"]
    for k, lab in SAMPLES:
        et = sm["event_type"][k]
        L.append(f"| {lab} | {sum(et.values())} | {et.get('Exploitive', 0)} | {et.get('Disruptive', 0)} | {et.get('Mixed', 0)} |")
    na = Counter(x["price_coverage"] for x in sm["new_not_analyzable"])
    L += ["", f"- 新期間不可估計 {len(sm['new_not_analyzable'])} 筆：{dict(na)}："
          + "、".join(f"{x['symbol']}（{x['event_type']}）" for x in sm["new_not_analyzable"]) + "。",
          f"- 新期間證實日與 t0 不同而重算者 {sm['confirm_recomputed_new']} 筆，算不出者 {sm['car_confirm_missing_new']} 筆；"
          f"t0 順延算不出者 {sm['car_next_missing_new']} 筆。", ""]

    L += ["## 平均 CAR（百分點）", "", "| 樣本 | 組 | n | 平均 | 中位數 | 95% CI | 群聚 95% CI | 群聚數 |", "|---|---|---|---|---|---|---|---|"]
    for k, lab in SAMPLES:
        h = s["H1_mean_car"][k]
        L.append(f"| {lab} | 全部 | {h['n']} | {f(h['mean_pp'])} | {f(h['median_pp'])} | {ci(h['ci95_pp'])} | "
                 f"{ci(h.get('cluster_ci95_pp'))} | {h.get('cluster_count')} |")
        for g, gl in (("opimpact", "營運影響"), ("exploitive", "Exploitive"), ("issuer_core_halt_Y", "發行人核心停擺")):
            h = s["groups"][k][g]
            L.append(f"| {lab} | {gl} | {h['n']} | {f(h.get('mean_pp'))} | {f(h.get('median_pp'))} | {ci(h.get('ci95_pp'))} | "
                     f"{ci(h.get('cluster_ci95_pp'))} | {h.get('cluster_count')} |")

    L += ["", "## 主要比較（差距 = 前組 − 後組，百分點）", ""]
    for q, ql in RQS:
        L += [f"### {ql}", "", "| 樣本 | n 前 | n 後 | 平均 前 | 平均 後 | 差距 | Welch 95% CI | Welch p | 秩和 p |",
              "|---|---|---|---|---|---|---|---|---|"]
        for k, lab in SAMPLES:
            c = s["results"][k][q]
            L.append(f"| {lab} | {c['n_a']} | {c['n_b']} | {f(c.get('mean_a_pp'))} | {f(c.get('mean_b_pp'))} | "
                     f"{f(c.get('difference_pp'))} | {ci(c.get('welch_ci95_pp'))} | {p(c.get('welch_p_two_sided'))} | "
                     f"{p(c.get('rank_sum_p_two_sided'))} |")
        L += ["", "| 樣本 | 群聚 CI（CR1） | 年份固定效果（HC1） | 控制 ln 市值、P/B + 年份固定效果（HC1） |", "|---|---|---|---|"]
        for k, lab in SAMPLES:
            c = s["results"][k][q]
            L.append(f"| {lab} | {model(c, 'cluster')} | {model(c, 'year_fe_hc1')} | {model(c, 'controls_year_fe_hc1')} |")
        L.append("")

    h, v = s["holm"], s["verdict"]
    L += ["## 判定（依 docs/tasks_v4.md T6.2 寫定的規則）", "",
          f"- Holm：RQ2a 合併年份固定效果 p = {p(h['RQ2a_pooled_year_fe_p'])} → 校正後 {p(h['adjusted']['RQ2a'])}；"
          f"RQ2b 新期間 Welch p = {p(h['RQ2b_new_welch_p'])} → 校正後 {p(h['adjusted']['RQ2b'])}。",
          f"- RQ2a：合併 CI 不含 0 = {v['RQ2a']['pooled_year_fe_ci_excludes_0']}；新期間同號 = {v['RQ2a']['new_same_sign']}；"
          f"**{'支持' if v['RQ2a']['supported'] else '不支持'}**。",
          f"- RQ2b：新期間 CI 不含 0 = {v['RQ2b']['new_welch_ci_excludes_0']}；**{'支持' if v['RQ2b']['supported'] else '不支持'}**。", ""]

    L += ["## 穩健性（Welch 差距與 95% CI）", ""]
    for k, lab in (("new", "新期間"), ("pooled", "合併")):
        for q in ("RQ2a", "RQ2b"):
            L += [f"### {lab} {q}", "", "| 設定 | n 前 | n 後 | 差距 | 95% CI | p |", "|---|---|---|---|---|---|"]
            c = s["results"][k][q]
            L.append(f"| 基準 | {c['n_a']} | {c['n_b']} | {f(c['difference_pp'])} | {ci(c['welch_ci95_pp'])} | {p(c['welch_p_two_sided'])} |")
            for name, c in s["robustness"][k][q].items():
                if name == "a3_weighted":
                    m = c["a3_weighted_hc1"]
                    L.append(f"| {ROBUST[name]} | {c['n_a']} | {c['n_b']} | {f(m['treat_coef_pp'])} | {ci(m['treat_ci95_pp'])} | "
                             f"{p(m['treat_p_two_sided'])} |")
                else:
                    L.append(f"| {ROBUST[name]} | {c['n_a']} | {c['n_b']} | {f(c.get('difference_pp'))} | "
                             f"{ci(c.get('welch_ci95_pp'))} | {p(c.get('welch_p_two_sided'))} |")
            L.append("")

    e = s["exploratory_new"]
    c = e["core_halt_Y_vs_NU_within_opimpact"]
    L += ["## 探索性（新期間，不作確認性結論）", "",
          f"- 營運影響組內核心停擺 Y 對 N/U：{c['n_a']} 對 {c['n_b']}，差距 {f(c['difference_pp'])}，CI {ci(c['welch_ci95_pp'])}，"
          f"p = {p(c['welch_p_two_sided'])}。",
          "- UMD 停擺天數：" + "、".join(f"{d} {v['n']} 筆" for d, v in e["downtime"].items()) + "。", ""]

    ev = read(OUT / "events_car_v4.csv")
    new = [r for r in ev if r["period"] == "new" and r["car_pp"]]
    top = sorted(new, key=lambda r: -abs(float(r["car_pp"])))[:5]
    L += ["## 新期間絕對 CAR 最大的 5 筆", "", "| 代號 | t0 | 類型 | CAR |", "|---|---|---|---|"]
    L += [f"| {r['symbol']} | {r['t0']} | {r['event_type']} | {float(r['car_pp']):+.2f} |" for r in top]
    (OUT / "summary_v4.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
