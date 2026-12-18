"""Recompute the original RQ1 and RQ2 using the frozen v4 pooled sample."""
import csv
from collections import Counter

import numpy as np
from scipy import stats

if __package__:
    from . import analyze_v4 as v4
else:
    import analyze_v4 as v4
import analyze


def export_rows(rows):
    sources = {("main", r["source_slug"]): r for r in v4.v3.read(analyze.DATA / "raw/events.csv")}
    for year in range(2021, 2025):
        for r in v4.v3.read(v4.V4 / f"events_v4_{year}.csv"):
            sources["new", r["slug"]] = r
    fields = ("source_slug", "period", "organization", "symbol", "cik", "event_country",
              "event_type", "announcement_date", "t0", "year", "t0_rule", "confirm_t0",
              "source_url", "date_evidence_url", "status_main", "price_coverage", "estimation_n",
              "car_pp", "car_next_pp", "ln_market_cap", "pb", "finance_final_source",
              "filing_check_status", "earnings_202_auto", "any_tagged_8k_auto", "filing_items_auto",
              "in_rq1", "in_rq2_ols", "merge_note")
    target = analyze.DATA / "events.csv"
    staged = target.with_suffix(".csv.tmp")
    with staged.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            valid = row["car_pp"] is not None
            source = sources[row["period"], row["source_slug"]]
            writer.writerow(dict(row, event_country=source.get("event_country", source.get("country")),
                                 source_url=source.get("source_url", source.get("first_source_url")),
                                 date_evidence_url=source.get("date_evidence_url", source.get("confirm_source_url")),
                                 in_rq1=int(valid), in_rq2_ols=int(valid and has_controls(row))))
    staged.replace(target)


def has_controls(row):
    return all(row[k] is not None and np.isfinite(row[k]) for k in ("ln_market_cap", "pb"))


def joint_test(x, y):
    """HC1 Wald F test for both event-type indicators conditional on other covariates."""
    n, k = x.shape
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != k:
        raise ValueError("Singular pooled design")
    influence = np.linalg.solve(x.T @ x, x.T)[1:3] * (y - x @ beta)
    cov = influence @ influence.T * n / (n - k)
    f = beta[1:3] @ np.linalg.solve(cov, beta[1:3]) / 2
    return f, stats.f.sf(f, 2, n-k)


def standardize(events, target):
    counts = Counter(r["event_type"] for r in target)
    return sum(n / len(target) * np.mean([r["car_pp"] for r in events if r["event_type"] == kind])
               for kind, n in counts.items())


def display_p(p, *, inline=False):
    if p < 0.001:
        return "< 0.001"
    return ("= " if inline else "") + f"{p:.4f}"


def rq1_checks(events, original, extended, index, appendix):
    lines = ["", "#### 樣本來源、效果量與事件窗群聚", "",
             "|來源|標準差|一般標準誤|Cohen’s d|一般 t 值|重疊窗群數|群聚雙尾 p|",
             "|---|---:|---:|---:|---:|---:|---:|"]
    samples = []
    for label, rows in [("原始來源", original), ("延伸來源", extended), ("合併", events)]:
        y = np.array([r["car_pp"] for r in rows])
        samples.append(y)
        sd = y.std(ddof=1)
        groups, p = analyze.overlap_mean_p(rows, index)
        lines.append(f"|{label}|{sd:.3f}|{stats.sem(y):.3f}|{y.mean()/sd:.3f}|"
                     f"{y.mean()/stats.sem(y):.3f}|{groups}|{display_p(p)}|")
        appendix.append(f"|{label}（重疊窗群聚）|—|{p:.8g}|")

    a, b, pooled = samples
    diff = stats.ttest_ind(b, a, equal_var=False)
    lo, hi = diff.confidence_interval()
    ordered = np.sort(pooled)
    nonzero = pooled[pooled != 0]
    sign_p = stats.binomtest(int(sum(nonzero < 0)), len(nonzero)).pvalue
    appendix.extend([f"|延伸減原始（Welch）|—|{diff.pvalue:.8g}|",
                     f"|負值比例（符號檢定）|—|{sign_p:.8g}|"])
    sizes = Counter(v4.v3.cluster_ids(events, index))
    largest = max(sizes.values())
    lines.extend(["",
        "延伸樣本事件較多，CAR 的標準差也較低，因此平均值的標準誤較小。"
        "兩組各自相對零的 p 值無法回答兩組平均值是否不同。"
        f"直接比較「延伸減原始」得到 {b.mean()-a.mean():.3f} 個百分點"
        f"（95% CI {lo:.3f} 至 {hi:.3f}，Welch 雙尾 p = {diff.pvalue:.4f}）。"
        "目前證據不足以判定兩組平均反應有差異，區間仍容許兩個方向的差距。", "",
        "依事件窗重疊分群後，原始樣本的雙尾檢定未達 5% 顯著水準，延伸與合併樣本仍達顯著。"
        f"若進一步把同一發行人的事件連鎖合併，{len(sizes)} 群中最大一群涵蓋 {largest} 筆"
        f"（{largest/len(events):.1%}）。群組規模過度集中，故不採用此分群的 p 值作為穩健性證據。", "",
        "#### 極端值與報酬方向", "",
        f"將 CAR 排序後，兩端各移除 5 筆或 10 筆，平均值分別為 {ordered[5:-5].mean():.3f}% "
        f"與 {ordered[10:-10].mean():.3f}%。兩端各做 1% 縮尾處理（Winsorization）後，"
        f"平均值為 {stats.mstats.winsorize(ordered, limits=0.01).mean():.3f}%。"
        "這些描述性結果顯示，整體負向平均值對少數極端報酬不敏感。", "",
        f"在 {len(nonzero)} 筆非零 CAR 中，負值占 {np.mean(nonzero < 0):.2%}。"
        f"以正負機率各半為虛無假設，雙尾符號檢定 p {display_p(sign_p, inline=True)}。"
        "此檢定只考慮方向，無法估計跌幅。"])
    return lines


def main():
    rows = v4.load_merged()
    assert len(rows) == len({r["source_slug"] for r in rows})
    assert len(rows) == len({(r["symbol"], r["t0"]) for r in rows})
    events = v4.attach_car(rows, main_only=False)
    saved = {r["source_slug"]: r for r in v4.v3.read(v4.OUT / "events_car_v4.csv") if r["car_pp"]}
    assert len(saved) == len(events)
    for r in events:
        r["car_m1_p1_pp"] = r["car_pp"]
        np.testing.assert_allclose(r["car_pp"], float(saved[r["source_slug"]]["car_pp"]), atol=1e-9)
    complete = [r for r in events if has_controls(r)]
    assert all(r["event_type"] in analyze.MODELED_EVENT_TYPES for r in events)
    assert len(events) == 457 and len(complete) == 405
    original_rows = [r for r in events if r["period"] == "main"]
    extended = [r for r in events if r["period"] == "new"]
    no_earnings = [r for r in events if r["earnings_202_auto"] == "0"]
    lines = ["### 5.1 RQ1　平均 CAR 是否低於零？", "",
             "|樣本|事件數|平均 CAR|95% CI|左尾 p|雙尾 p|", "|---|---:|---:|---|---:|---:|"]

    appendix = ["## 附錄　檢定 p 值明細", "",
                "下表保留較多有效位數以供核對。除另有標示外，均為各樣本平均 CAR 相對零的單樣本 t 檢定，未做多重校正。", "",
                "|樣本或檢定|左尾 p|雙尾 p|", "|---|---:|---:|"]

    def summarize(label, sample):
        y = np.array([r["car_pp"] for r in sample])
        mean, p, left = analyze.mean_test(y)
        test = stats.ttest_1samp(y, 0)
        np.testing.assert_allclose(p, test.pvalue)
        lo, hi = test.confidence_interval()
        lines.append(f"|{label}|{len(y)}|{mean:.3f}|{lo:.3f} 至 {hi:.3f}|{display_p(left)}|{display_p(p)}|")
        appendix.append(f"|{label}|{left:.8g}|{p:.8g}|")

    summarize("合併主分析", events)
    summarize("原始來源", original_rows)
    summarize("延伸來源", extended)
    summarize("與 RQ2 迴歸相同樣本", complete)
    summarize("排除已知財報重疊", no_earnings)
    summarize("估計窗至少 120 天", [r for r in events if int(r["estimation_n"]) >= 120])
    summarize("事件日延後一個交易日", [dict(r, car_pp=r["car_next_pp"]) for r in events if r["car_next_pp"] is not None])
    summarize("排除絕對 CAR 最大一筆", sorted(events, key=lambda r: abs(r["car_pp"]))[:-1])
    for r in events:
        r["confound_status"] = {"0": "no_tagged_8k_found", "1": "recorded_8k"}.get(
            r["any_tagged_8k_auto"]) if r["filing_check_status"] == "ok" else None
    clean = [r for r in events if r["confound_status"] == "no_tagged_8k_found"]
    summarize("未找到指定 8-K", clean)
    summarize("找到指定 8-K", [r for r in events if r["confound_status"] == "recorded_8k"])
    days = sorted({r["date"] for path in (v4.ROOT / "data/prices.csv", v4.V4 / "prices/prices_v4.csv")
                   for r in v4.v3.read(path) if r["symbol"] == "SPY"})
    index = {d: i for i, d in enumerate(days)}
    lines.extend(rq1_checks(events, original_rows, extended, index, appendix))
    std = standardize(events, original_rows)
    lines.extend(["", "#### 樣本類型占比",
                  "", f"將合併後各類平均 CAR 按原始樣本的類型比例加權，得到 {std:.3f}%。"
                  "這項描述性比較只改變類型占比，無法還原母體抽樣機率。",
                  "", "### 5.2 RQ2　三類事件的 CAR 相差多少？", "",
                  "|類型|事件數|平均 CAR|95% CI|左尾 p|雙尾 p|", "|---|---:|---:|---|---:|---:|"])
    group_p = []
    for kind in analyze.MODELED_EVENT_TYPES:
        group = [r for r in events if r["event_type"] == kind]
        summarize(kind, group)
        group_p.append(analyze.mean_test([r["car_pp"] for r in group])[1])
    adjusted = v4.v3.holm(group_p)
    lines.extend(["", "三組相對零的雙尾檢定另做 Holm 校正後，" + "、".join(
        f"{kind} p = {p:.5g}" for kind, p in zip(analyze.MODELED_EVENT_TYPES, adjusted)) + "。"])
    lines.extend(["", "![三類事件的 CAR 分布](charts/car-by-event-type.png)", "",
                  "各組與零的檢定無法判斷組間差異。以下以全樣本進行 Welch 兩兩比較。", "",
                  "|差值|估計|95% CI|雙尾 p|Holm p|", "|---|---:|---|---:|---:|"])
    pairs = analyze.welch_contrasts(events)
    holm = 0
    for i, ((a, b), (diff, ci, p)) in enumerate(sorted(pairs.items(), key=lambda x: x[1][2])):
        holm = min(1, max(holm, (len(pairs)-i)*p))
        lines.append(f"|{a} − {b}|{diff:.3f}|{ci}|{p:.4f}|{holm:.4f}|")
    lines.extend(["", f"前兩個 OLS 模型使用相同的 {len(complete)} 筆完整資料。後兩個模型分別在財務控制模型加入年份效果或排除財報重疊。"
                  "各模型採 HC1 穩健標準誤，括號內為事件數。每組第三列改以 Disruptive 為基準。", "",
                  "|模型|類型差值|估計|標準誤|95% CI|雙尾 p|", "|---|---|---:|---:|---|---:|"])
    finance = ["ln_market_cap", "pb"]
    joint = []
    financial_terms = []
    for label, sample, controls, fe in [
        ("僅類型", complete, [], False),
        ("控制對數市值與 P/B", complete, finance, False),
        ("另加年份固定效果", complete, finance, True),
        ("另排除已知財報重疊", [r for r in no_earnings if has_controls(r)], finance, False),
    ]:
        y = np.array([r["car_pp"] for r in sample])
        years = sorted({r["year"] for r in sample})[1:] if fe else []
        original = analyze.regression(sample, [(k, k) for k in controls])
        if controls and not fe and sample is complete:
            for key, name in zip(controls, ["對數市值", "P/B"]):
                beta, pv = original[key]
                financial_terms.append(f"|{name}|{beta:.4f}|{pv:.4f}|")
        for a, b in pairs:
            other, = set(analyze.MODELED_EVENT_TYPES) - {a, b}
            x = np.array([[1, r["event_type"] == a, r["event_type"] == other,
                           *[r[k] for k in controls], *[r["year"] == year for year in years]] for r in sample], float)
            fit = v4.ols(y, x, ["const", "treat", other, *controls, *years])
            if (a, b) == ("Disruptive", "Exploitive"):
                f, fp = joint_test(x, y)
                joint.append(f"|{label}|{len(y)}|{f:.3f}|{fp:.4f}|")
            coef, p = fit["treat_coef_pp"], fit["treat_p_two_sided"]
            if not fe and b == analyze.REFERENCE_EVENT_TYPE:
                np.testing.assert_allclose([coef, p], original[a])
            lo, hi = fit["treat_ci95_pp"]
            lines.append(f"|{label}（{len(y)}）|{a} − {b}|{coef:.3f}|{fit['treat_se']:.3f}|{lo:.3f} 至 {hi:.3f}|{p:.4f}|")
    lines.extend(["", "主模型的財務變數係數表示其他條件相同時，變數增加一單位所對應的 CAR 百分點差異。", "",
                  "|變數|係數|雙尾 p|", "|---|---:|---:|", *financial_terms,
                  "", "兩個類型指標的 HC1 Wald 聯合檢定以三組條件平均相同為虛無假設，採 F 近似。", "",
                  "|模型|事件數|F|p|", "|---|---:|---:|---:|", *joint])
    export_rows(rows)
    report = "\n".join(lines) + "\n"
    publish(rows, events, complete, report, "\n".join(appendix))


def publish(rows, events, complete, results, appendix):
    import plot_car
    template = analyze.REPORT_TEMPLATE.read_text(encoding="utf-8")
    intro = template[template.index("## 1."):template.index("## 3.")]
    methods = template[template.index("## 4."):template.index("## 5.")].replace("沿用原事件篩選條件、", "")
    refs = template[template.index("## 參考文獻"):]
    checked = sum(bool(r["confound_status"]) for r in events)
    car = plot_car.values(events)
    test = stats.ttest_1samp(car, 0)
    ci = test.confidence_interval()
    sd = car.std(ddof=1)
    counts = []
    for period, label in [("main", "[原始樣本](../data/raw/events.csv)"),
                          ("new", "[延伸樣本](../analysis/v4/merged_v4.csv)"), (None, "合計")]:
        sizes = [sum(period is None or r["period"] == period for r in data) for data in (rows, events, complete)]
        counts.append(f"|{label}|{sizes[0]}|{sizes[1]}|{sizes[2]}|")
    flow = "\n".join(counts)
    body = f"""# 美國上市公司資安事件與短期股價反應

## 摘要

原始與延伸樣本合計 **{len(events)} 筆事件、{len(set(r['symbol'] for r in events))} 個美股代號**。資安事件公開前後三個交易日的平均累積異常報酬（CAR）為 **{car.mean():.3f}%**（SD = {sd:.3f}%，95% CI {ci.low:.3f}% 至 {ci.high:.3f}%）。單樣本 t 檢定顯示平均 CAR 顯著低於零，t({len(car)-1}) = {test.statistic:.3f}，雙尾 p {display_p(test.pvalue, inline=True)}，Cohen’s d = {car.mean()/sd:.3f}。相對於事件間的報酬波動，標準化效果偏小。依重疊事件窗調整標準誤後，合併樣本的平均 CAR 仍顯著為負。

原始與延伸樣本的平均 CAR 差異未達顯著。控制事件前的對數市值與股價淨值比（P/B）後，三類事件的兩兩差異也均未達顯著。

{intro}## 3. 資料來源、樣本與變項

以 University of Maryland Cyber Events Database（UMD）的公開紀錄比對美國上市發行人，包含可查證的受控子公司及 ADR。依首次公開日與交易時段判定事件交易日，休市或確認盤後發布時順延至下一交易日。樣本事件日涵蓋 {min(r['t0'] for r in events)} 至 {max(r['t0'] for r in events)}。

|來源|去重後|可估計 CAR|財務資料完整且有 CAR|
|---|---:|---:|---:|
{flow}

延伸樣本取自 2021–2024 年的 UMD 抽樣框，按類型抽樣。318 筆中有 290 筆符合事件日下限，排除 5 筆重複紀錄及 20 筆無法估計 CAR 的事件。合併後確認事件識別碼及股票代號與交易日的組合均無重複。原始資料有 1 筆事件日落在 2024 年，延伸資料有 3 筆落在 2025 年，因此來源分組不能視為兩個互斥時期。年份一律以實際事件交易日計算。

兩批均採事件前的對數市值與 P/B 修訂值，包含股數分割調整及可查證的財務補值。原始來源可進入迴歸的事件由 163 筆增為 174 筆。合併後仍有 52 筆缺少至少一項，僅在財務迴歸及其同樣本比較時排除。各筆納入狀態可查[事件分析表](../data/events.csv)。

{methods}### 4.3 合併後的補充檢查

單樣本 Cohen’s d 為平均 CAR 除以樣本標準差，衡量平均報酬偏離零的幅度。一般單樣本檢定的 t 值等於 d 乘以樣本數的平方根。正文將低於 0.001 的 p 值簡記為 p < 0.001，附錄列出較高精度的數值。

RQ1 的主要檢定為合併樣本平均 CAR 相對零的檢定。來源間 Welch 檢定、極端值處理與符號檢定均為事後補充分析，未做多重校正。這些分析使用同一批資料，不能視為獨立驗證。一般 t 檢定、Welch 檢定與符號檢定均假設事件獨立。重疊事件窗群聚允許群內相關，但仍假設不同群之間獨立。

主分析保留三種類型，所有事件等權。另以實際事件年固定效果控制共同年度變動，並單獨檢查排除已知財報重疊的結果。財報重疊指三日內出現含 Item 2.02 的 8-K 或 8-K/A。此檢查保留無相同項目可查的外國發行人，另列的指定 8-K 分組則限完成查核者。這些均為補充分析。

## 5. 實證結果

457 筆事件中有 {sum(car < 0)} 筆（{np.mean(car < 0):.1%}）CAR 為負，中位數為 {np.median(car):.3f}%。右圖放大 ±10% 的區間，估計仍保留區間外的觀測值，除非表中另有註明。下表報酬與差值均以百分點表示。

![三日 CAR 全距與中央區間](charts/car-distribution.png)

{results}
### 5.3 同期申報與事件時間

依 SEC 申報紀錄查核事件窗內含 Item 1.01、2.01、2.02、2.05 或 5.02 的 8-K 或 8-K/A。下圖涵蓋 {checked} 筆，排除 {len(events)-checked} 筆無法按相同項目查核的外國發行人事件。未找到指定申報仍可能有其他同期消息。

![同期申報分組](charts/car-by-8k.png)

時間圖標出 CAR 最低的三筆事件。各年抽樣方式與事件數不同，點的密度無法反映資安事件實際發生率。

![事件日與三日 CAR](charts/car-timeline.png)

## 6. 討論與限制

**經濟意義。** 平均 CAR 約為 −0.8%，相當於三日累積報酬較市場模型預期低約 0.8 個百分點。以事件前市值 100 億美元的公司為例，按樣本平均 CAR 粗估，對應約 {round(abs(car.mean())*10000, -2):,.0f} 萬美元的市值差額。這只是量級示例，無法據此推算個別公司的實際損失或資安事件的因果效果。

**推論限制。** 同一發行人可能在不同日期重複出現，重疊事件窗分群未涵蓋所有跨期相關性。原始樣本的顯著性對分群方式較敏感。兩批資料的抽樣方式與年份分布不同，來源差異也無法單獨識別時間趨勢。

**Mixed 的顯著性取決於檢定問題。** 三組各自與零比較時，Exploitive 與 Mixed 在 5% 水準顯著為負。這些 p 值未做多重校正，若將三次檢定一起做 Holm 校正，Mixed 的 p 約為 0.0955。直接比較 Mixed 與 Exploitive 時，平均差為 −0.215 個百分點，95% 信賴區間跨越零。迴歸中同一差值為 +0.122 個百分點，其中也包含改用完整樣本的影響。

**樣本組成與同期消息。** 延伸來源的 Mixed 占 75/265，原始來源為 13/192。合併分析對每筆事件給予相同權重，平均值受樣本組成影響。按原始類型占比重算後，平均 CAR 仍為負。排除已知財報重疊後，整體負向反應仍顯著。同期其他消息與公開時點的不確定性限制因果解讀。RQ2 採事件獨立近似，同一發行人重複出現可能使標準誤偏小。

## 7. 結論

合併樣本支持 H1。即使對重疊事件窗採群聚標準誤，平均 CAR 仍顯著為負。RQ2 的全樣本比較與完整資料迴歸均未發現顯著組間差異。加入年份固定效果或排除已知財報重疊後，聯合檢定結論相同。信賴區間仍容許具有經濟意義的差距。

{refs.rstrip()}

{appendix}
"""
    plot_car.main(events)
    (v4.ROOT / "output/report.md").write_text(body, encoding="utf-8")
    try:
        print(results)
    except UnicodeEncodeError:
        print("Report written to output/report.md (UTF-8)")


if __name__ == "__main__":
    main()
