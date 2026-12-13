"""由 output/summary_v3.json 與 events_v3.csv 產生 output/summary.md（報告只引用這個檔案的數字）。

    python analysis/v3/make_summary_v3.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"

ROBUST = {
    "baseline": "基準",
    "exclude_recorded_8k": "排除同期指定 8-K（main 旗標）",
    "drop_top1_abs_car": "拿掉絕對 CAR 最大的 1 筆",
    "drop_top2_abs_car": "拿掉絕對 CAR 最大的 2 筆",
    "drop_top3_abs_car": "拿掉絕對 CAR 最大的 3 筆",
    "next_session_car": "事件日順延一個交易日",
    "only_included_car_sample": "只用原篩選條件樣本",
    "audit_date_rule": "改用查核包日期（日期規則敏感度）",
}


def f(x, d=2):
    return "—" if x is None else f"{x:+.{d}f}"


def p(x):
    return "—" if x is None else (f"{x:.2e}" if x < 0.001 else f"{x:.3f}")


def ci(v):
    return "—" if not v else f"[{v[0]:+.2f}, {v[1]:+.2f}]"


def crow(label, c):
    return (f"| {label} | {c['n_a']} | {c['n_b']} | {f(c.get('mean_a_pp'))} | {f(c.get('mean_b_pp'))} | "
            f"{f(c.get('difference_pp'))} | {ci(c.get('welch_ci95_pp'))} | {p(c.get('welch_p_two_sided'))} |")


CHEAD = ["| 比較 | n（A） | n（B） | A 平均 | B 平均 | A − B | Welch 95% CI | p |", "|---|---|---|---|---|---|---|---|"]


def group_table(title, groups):
    lines = [f"### {title}", "", "| 組 | n | 平均 | 中位數 | 一般 95% CI | 群聚 95% CI |", "|---|---|---|---|---|---|"]
    for name, g in groups.items():
        lines.append(f"| {name} | {g['n']} | {f(g.get('mean_pp'))} | {f(g.get('median_pp'))} | {ci(g.get('ci95_pp'))} | "
                     f"{ci(g.get('cluster_ci95_pp')) if g.get('cluster_ci95_pp') else '—（群聚數 < 10）'} |")
    return lines + [""]


def ols_line(c, dummy):
    o = c["ols_with_size_pb"]
    k = o["coefficients"][dummy]
    return f"- OLS（CAR ~ {dummy} + ln 市值 + P/B，HC1，n = {o['n']}）：係數 {f(k['coef_pp'])}（SE {k['se']:.2f}，p = {p(k['p_two_sided'])}）。"


def render():
    s = json.loads((OUT / "summary_v3.json").read_text(encoding="utf-8"))
    with (OUT / "events_v3.csv").open(encoding="utf-8-sig", newline="") as fh:
        events = list(csv.DictReader(fh))
    smp, h1 = s["sample"], s["H1"]
    a, b = s["RQ2a_opimpact_vs_exploitive"], s["RQ2b_Y_vs_N"]
    L = ["# v3 分析數字摘要（自動產生，請勿手改）", "",
         "由 `make_summary_v3.py` 從 `output/summary_v3.json`、`output/events_v3.csv` 產生。CAR[-1,+1]，單位為百分點（pp）。", "",
         "## 輸入", "",
         f"- {s['inputs']['method']}",
         f"- events.csv SHA-256 `{s['inputs']['head_events_sha256']}`；prices.csv `{s['inputs']['prices_sha256']}`",
         f"- 查核包 `{s['inputs']['audit_sha256']}`；嚴重度編碼 `{s['inputs']['severity_sha256']}`", "",
         "## 樣本", "",
         f"- 事件 {smp['n']} 筆；類型：" + "、".join(f"{k} {v}" for k, v in smp["event_type"].items()),
         "- 首次營運狀態（查核包，eligibility = confirmed）：" + "、".join(f"{k} {v}" for k, v in smp["operations_first"].items()),
         "- 同期指定 8-K：" + "、".join(f"{k} {v}" for k, v in smp["confound_status"].items()),
         f"- 查核包日期與 main 不同、且可改算的事件：{smp['audit_date_changed_n']} 筆", "",
         "## H1 平均 CAR", "",
         f"- n = {h1['n']}，平均 {f(h1['mean_pp'])}，中位數 {f(h1['median_pp'])}，一般 95% CI {ci(h1['ci95_pp'])}，"
         f"群聚數 {h1['cluster_count']}，群聚 95% CI {ci(h1['cluster_ci95_pp'])}，群聚 p = {p(h1['cluster_p_two_sided'])}。", ""]
    L += group_table("依 UMD 類型", s["groups_by_type"])
    L += group_table("營運影響組（Disruptive + Mixed）對 Exploitive", {"營運影響": s["groups_opimpact"]["opimpact"],
                                                                     "Exploitive": s["groups_opimpact"]["exploitive"]})
    L += group_table("依首次營運狀態", s["groups_operations_first"])
    L += ["## 主要比較", "", *CHEAD,
          crow("RQ2a 營運影響 − Exploitive", a), crow("RQ2b Y − N", b),
          crow("（描述）Disruptive − Exploitive", s["descriptive"]["disruptive_vs_exploitive"]),
          crow("（描述）Mixed − Exploitive", s["descriptive"]["mixed_vs_exploitive"]), "",
          f"- RQ2a 秩和 p = {p(a['rank_sum_p_two_sided'])}；RQ2b 秩和 p = {p(b['rank_sum_p_two_sided'])}。",
          ols_line(a, "opimpact"), ols_line(b, "Y"),
          f"- Holm 校正後：RQ2a p = {p(s['holm_adjusted_p']['RQ2a'])}，RQ2b p = {p(s['holm_adjusted_p']['RQ2b'])}。", "",
          "類型 × 首次營運狀態：", "", "| 類型 | Y | N | U | 無資料 |", "|---|---|---|---|---|"]
    xt = s["descriptive"]["crosstab_type_by_operations"]
    for t in ("Exploitive", "Disruptive", "Mixed"):
        L.append(f"| {t} | " + " | ".join(str(xt[f"{t}|{o}"]) for o in ("Y", "N", "U", "missing")) + " |")
    L += ["", "## 穩健性檢查", "", "| 設定 | RQ2a n | RQ2a 差距 | RQ2a 95% CI | RQ2b n | RQ2b 差距 | RQ2b 95% CI |",
          "|---|---|---|---|---|---|---|"]
    for k, label in ROBUST.items():
        x, y = s["robustness"][k]["RQ2a_opimpact_vs_exploitive"], s["robustness"][k]["RQ2b_Y_vs_N"]
        L.append(f"| {label} | {x['n_a']}/{x['n_b']} | {f(x.get('difference_pp'))} | {ci(x.get('welch_ci95_pp'))} | "
                 f"{y['n_a']}/{y['n_b']} | {f(y.get('difference_pp'))} | {ci(y.get('welch_ci95_pp'))} |")
    e = s["earnings_overlap_check"]
    L += ["", "## 同期財報檢查（營運影響組的 8-K 項目經人工查證）", "",
          f"- 營運影響組中有同期指定 8-K 者 {e['opimpact_recorded_8k_n']} 筆，其中含 Item 2.02（財報）{e['opimpact_item_202_n']} 筆，"
          f"平均 {f(e['opimpact_item_202_group']['mean_pp'])}。查證清單見 `inputs/opimpact_8k_items.csv`。", "", *CHEAD,
          crow("營運影響（排除 Item 2.02）− Exploitive（排除全部同期 8-K）", e["opimpact_excl_item202_vs_exploitive_excl_recorded8k"]),
          crow("Y（排除 Item 2.02）− N（排除全部同期 8-K）", e["Y_excl_item202_vs_N_excl_recorded8k"]), ""]
    sev = s["severity_exploratory"]
    L += ["## 嚴重度（探索性，營運影響組內，單一編碼者）", "",
          "編碼：" + "；".join(f"{k} " + "、".join(f"{a2} {b2}" for a2, b2 in v.items()) for k, v in sev["codes"].items()), "",
          "| 分組（A vs B） | n（A） | n（B） | A 平均 | B 平均 | A − B | Welch 95% CI | p |", "|---|---|---|---|---|---|---|---|"]
    for x in sev["splits_within_opimpact"]:
        L.append(crow(x["split"], x))
    sp = sev["spearman_downtime_vs_car"]
    c = sev["issuer_core_halt_vs_exploitive"]
    L += ["", f"- 停擺時間等級與 CAR 的 Spearman ρ = {sp['rho']:+.2f}（n = {sp['n']}，p = {p(sp['p_two_sided'])}）。", "", *CHEAD,
          crow("發行人本身且核心停擺 − Exploitive", c),
          crow("同上，排除同期指定 8-K", c["excluding_recorded_8k"]), ""]
    op = sorted([r for r in events if r["opimpact"] == "1"], key=lambda r: float(r["car_pp"]))
    items = {r["source_slug"]: r for r in csv.DictReader((HERE / "inputs" / "opimpact_8k_items.csv").open(encoding="utf-8"))}
    L += ["## 營運影響事件逐筆", "", "| 代號 | t0 | 類型 | 首次營運 | 核心停擺 | 停擺時間 | 層級 | 同期 8-K 項目 | CAR |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in op:
        it = items.get(r["source_slug"], {}).get("items", "—")
        L.append(f"| {r['symbol']} | {r['t0']} | {r['event_type']} | {r['operations_first'] or '—'} | {r['core_halt']} | "
                 f"{r['downtime']} | {r['entity_level']} | {it} | {f(float(r['car_pp']))} |")
    return "\n".join(L) + "\n"


def main():
    (OUT / "summary.md").write_text(render(), encoding="utf-8")
    print("wrote output/summary.md")


if __name__ == "__main__":
    main()
