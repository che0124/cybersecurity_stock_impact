"""Rebuild the US event study from the curated events and observed prices."""

import argparse
import csv
import math
import re
from collections import Counter
from itertools import combinations
from pathlib import Path
from string import Template
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PREVIOUS_EXPORT = DATA / "raw/cyber_events_2026-11-13.csv"
ORIGINAL_EXPORT = DATA / "raw/cyber_events_2026-12-02.csv"
REPORT_TEMPLATE = ROOT / "docs/templates/report_template.md"
REFERENCE_EVENT_TYPE = "Exploitive"
MODELED_EVENT_TYPES = (REFERENCE_EVENT_TYPE, "Disruptive", "Mixed")
INCLUDED_CAR_SAMPLE = "included_car_sample"
REPORTED_CAR_SAMPLE = "included_public_report_sample"
SHORT_ESTIMATION_CAR_SAMPLE = "included_short_estimation_sample"
STANDARD_ESTIMATION_MINIMUM = 120
CAR_SAMPLE_ESTIMATION_MINIMUMS = {
    INCLUDED_CAR_SAMPLE: STANDARD_ESTIMATION_MINIMUM,
    REPORTED_CAR_SAMPLE: STANDARD_ESTIMATION_MINIMUM,
    SHORT_ESTIMATION_CAR_SAMPLE: 60,
}
FINANCIAL = (("ln_market_cap_proxy", "估算市值（自然對數）"), ("pb_proxy", "估算股價淨值比"))
REVIEW_LABELS = {
    "audited_no_qualifying_issuer": "已查核，未見符合條件的美國上市發行人",
    INCLUDED_CAR_SAMPLE: "納入三日 CAR 分析（原篩選條件）",
    REPORTED_CAR_SAMPLE: "納入三日 CAR 分析（公開報導，受影響情形待確認）",
    SHORT_ESTIMATION_CAR_SAMPLE: "納入三日 CAR 分析（較短估計窗）",
    "issuer_mapping_unresolved": "待確認發行人",
    "no_direct_match": "名稱無直接匹配",
    "listed_unconfirmed_incident": "可比對發行人，事件佐證待確認",
    "listed_insufficient_estimation_history": "估計窗行情不足",
    "listed_missing_supplier_prices": "已比對發行人，行情缺漏",
    "issuer_session_already_in_sample": "同一股票及分析交易日已納入",
    "first_disclosure_outside_study_period": "首次公開日在研究涵蓋期間之前",
    "nonvictim_role": "紀錄中的公司為服務供應商，缺乏自身受影響佐證",
    "nonvictim_reporter": "報導發布者缺乏自身受影響佐證",
    "name_collision": "名稱相符，發行人不符",
    "delisted_before_event": "事件前已下市",
    "not_us_exchange_listed": "未在美國交易所上市",
    "issuer_not_exchange_listed_at_event": "事件當時尚未在美國交易所上市",
}
PADDED_RECORD = re.compile(
    r"^([a-zA-Z0-9]{16}),\s*[01],\s*[^,]*,\s*([^,]*),"
)
PADDED_EVENT_TYPE = re.compile(
    r",\s*(" + "|".join((*MODELED_EVENT_TYPES, "Undetermined")) + r")\s*(?=,)"
)
QUADRATURE_NODES, QUADRATURE_WEIGHTS = np.polynomial.legendre.leggauss(96)


class OriginalEvent(NamedTuple):
    reported_date: str
    source: str
    event_type: str


def read_csv(path, *, strict=False):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle), [])
        handle.seek(0)
        if header == [key.strip() for key in header]:
            return list(csv.DictReader(handle, strict=strict))

        # Padded exports can include spaces after closing quotes. Parse those
        # in permissive mode and validate the field count below.
        reader = csv.reader(handle, skipinitialspace=True)
        fields = [field.strip() for field in next(reader)]
        rows = []
        for row in reader:
            if len(row) != len(fields):
                raise ValueError(f"Malformed CSV row in {path} at line {reader.line_num}")
            rows.append(dict(zip(fields, (value.strip() for value in row), strict=True)))
        return rows


def original_records(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        header = handle.readline()
        if header.startswith("slug,"):
            handle.seek(0)
            return {
                row["slug"]: OriginalEvent(row["reported_date"], row["source_url"], row["event_type"])
                for row in csv.DictReader(handle)
            }

        # The supplied export pads fields to fixed widths and leaves text
        # commas unquoted. Locate the type near its header offset to account
        # for a few lines with longer preceding fields.
        if header.split(",", 1)[0].strip() != "slug":
            raise ValueError("Unrecognized event export header")
        type_offset = next(
            field.start() for field in re.finditer(r"[^,]+", header)
            if field[0].strip() == "event_type"
        )
        records = {}
        for line in handle:
            match = PADDED_RECORD.match(line)
            if match:
                slug, reported_date = match.groups()
                types = PADDED_EVENT_TYPE.findall(line, type_offset - 21, type_offset + 49)
                if len(types) != 1:
                    raise ValueError(f"Could not identify the original event type for {slug}")
                records[slug] = OriginalEvent(reported_date.strip(), line, types[0])
        return records


def study_original_records():
    return original_records(PREVIOUS_EXPORT) | original_records(ORIGINAL_EXPORT)


def market_car(symbol, t0, prices, days, day_index, *, minimum_pairs=STANDARD_ESTIMATION_MINIMUM):
    index = day_index[t0]
    pairs = {}
    first = max(1, index - 250)
    for position in range(first, min(len(days), index + 2)):
        previous, current = days[position - 1 : position + 1]
        if all((ticker, day) in prices for ticker in (symbol, "SPY") for day in (previous, current)):
            pairs[position - index] = tuple(
                prices[ticker, current] / prices[ticker, previous] - 1
                for ticker in (symbol, "SPY")
            )
    sample = np.array([pair for offset, pair in pairs.items() if offset <= -31])
    if len(sample) < minimum_pairs or any(offset not in pairs for offset in (-1, 0, 1)):
        raise ValueError(f"Incomplete estimation or CAR window for {symbol} on {t0}")
    design = np.column_stack((np.ones(len(sample)), sample[:, 1]))
    params, _, rank, _ = np.linalg.lstsq(design, sample[:, 0], rcond=None)
    if rank != 2:
        raise ValueError(f"Unidentified market model for {symbol} on {t0}")
    alpha, beta = params
    car = sum(100 * (stock - alpha - beta * market) for stock, market in
              (pairs[offset] for offset in (-1, 0, 1)))
    return len(sample), car


def two_sided_t_p(t_stat, dof):
    # Integrate the Student t tail after the substitution x = sqrt(dof) * tan(theta).
    lower = math.atan(abs(t_stat) / math.sqrt(dof))
    half_width = (math.pi / 2 - lower) / 2
    theta = lower + half_width * (1 + QUADRATURE_NODES)
    scale = math.exp(math.lgamma((dof + 1) / 2) - math.lgamma(dof / 2)) / math.sqrt(math.pi)
    return min(1.0, 2 * scale * half_width * np.dot(QUADRATURE_WEIGHTS, np.cos(theta) ** (dof - 1)))


def confidence_interval(mean, error, dof):
    lower, upper = 0.0, 16.0
    for _ in range(44):
        midpoint = (lower + upper) / 2
        if two_sided_t_p(midpoint, dof) > 0.05:
            lower = midpoint
        else:
            upper = midpoint
    margin = error * (lower + upper) / 2
    return f"{mean - margin:.2f} 至 {mean + margin:.2f}"


def welch_contrasts(events):
    values = {
        event_type: np.array([row["car_m1_p1_pp"] for row in events if row["event_type"] == event_type])
        for event_type in MODELED_EVENT_TYPES
    }
    results = {}
    for reference, comparison in combinations(MODELED_EVENT_TYPES, 2):
        left, right = values[comparison], values[reference]
        if min(len(left), len(right)) < 2:
            continue
        difference = left.mean() - right.mean()
        first = left.var(ddof=1) / len(left)
        second = right.var(ddof=1) / len(right)
        variance = first + second
        if variance == 0:
            continue
        degrees = variance**2 / (first**2 / (len(left) - 1) + second**2 / (len(right) - 1))
        error = math.sqrt(variance)
        results[comparison, reference] = (
            difference, confidence_interval(difference, error, degrees), two_sided_t_p(difference / error, degrees)
        )
    return results


def fit_hc1(design, car):
    n, k = design.shape
    if n <= k:
        return None
    coefficients, _, rank, _ = np.linalg.lstsq(design, car, rcond=None)
    if rank != k:
        return None
    residuals = car - design @ coefficients
    inverse = np.linalg.inv(design.T @ design)
    weighted = design * residuals[:, None]
    dof = n - k
    correction = n / dof
    covariance = correction * (inverse @ weighted.T @ weighted @ inverse)
    errors = np.sqrt(np.diag(covariance))
    return [
        (coefficient, two_sided_t_p(coefficient / error, dof) if error else None)
        for coefficient, error in zip(coefficients, errors, strict=True)
    ]


def event_type_regression(events):
    counts = {key: sum(row["event_type"] == key for row in events) for key in MODELED_EVENT_TYPES}
    terms = [key for key, count in counts.items() if count]
    if not terms:
        return {}, counts
    design = np.array([[int(row["event_type"] == key) for key in terms] for row in events])
    car = np.array([row["car_m1_p1_pp"] for row in events])
    estimates = fit_hc1(design, car)
    if estimates is None:
        return {}, counts
    return {
        key: (coefficient, p if counts[key] > 1 else None)
        for key, (coefficient, p) in zip(terms, estimates, strict=True)
    }, counts


def regression(events, controls=()):
    observed_types = {row["event_type"] for row in events}
    type_terms = [key for key in MODELED_EVENT_TYPES[1:] if key in observed_types]
    terms = type_terms + [key for key, _ in controls]
    if REFERENCE_EVENT_TYPE not in observed_types or not type_terms:
        return {}
    design = np.array([
        [1] + [int(row["event_type"] == key) for key in type_terms]
        + [float(row[key]) for key, _ in controls]
        for row in events
    ])
    car = np.array([row["car_m1_p1_pp"] for row in events])
    estimates = fit_hc1(design, car)
    if estimates is None:
        return {}
    return {
        key: estimate for key, estimate in zip(terms, estimates[1:], strict=True)
    }


def estimate_cells(estimate):
    if estimate is None:
        return "— | —"
    coefficient, p = estimate
    p_text = f"{p:.4f}" if p is not None else "—"
    return f"{coefficient:.4f} | {p_text}"


def mean_test(values):
    sample = np.asarray(values, dtype=float)
    if len(sample) < 2:
        return None
    mean = sample.mean()
    error = sample.std(ddof=1) / np.sqrt(len(sample))
    if error == 0:
        return None
    p = two_sided_t_p(mean / error, len(sample) - 1)
    return mean, p, p / 2 if mean <= 0 else 1 - p / 2


def mean_row(report, label, values):
    result = mean_test(values)
    if result:
        mean, two_tail, left_tail = result
        n = len(values)
        interval = confidence_interval(mean, np.std(values, ddof=1) / math.sqrt(n), n - 1)
        report.append(f"| {label} | {n} | {mean:.4f} | {interval} | {left_tail:.4f} | {two_tail:.4f} |")
    else:
        report.append(f"| {label} | {len(values)} | — | — | — | — |")


def overlap_mean_p(events, day_index):
    scores = []
    right_edge = -1
    values = [row["car_m1_p1_pp"] for row in events]
    mean = np.mean(values)
    for row in sorted(events, key=lambda event: event["t0"]):
        center = day_index[row["t0"]]
        if center - 1 > right_edge:
            scores.append(0.0)
        scores[-1] += row["car_m1_p1_pp"] - mean
        right_edge = center + 1
    groups = len(scores)
    if groups < 2:
        return groups, None
    error = np.linalg.norm(scores) * np.sqrt(groups / (groups - 1)) / len(events)
    return groups, two_sided_t_p(mean / error, groups - 1) if error else None


def append_car_summary(report, groups):
    report.extend([
        "| 分組 | 筆數 | CAR 低於零 | 中位數 | 平均數 |",
        "|---|---:|---:|---:|---:|",
    ])
    for label, rows in groups:
        car = np.array([row["car_m1_p1_pp"] for row in rows])
        if len(car):
            negative = car < 0
            report.append(
                f"| {label} | {len(car)} | {negative.sum()} 筆（{negative.mean():.1%}） "
                f"| {np.median(car):.2f}% | {car.mean():.2f}% |"
            )
    report.append("")


def append_exploration(report, events, checked):
    car = np.array([row["car_m1_p1_pp"] for row in events])
    low_index = int(car.argmin())
    q1, q3 = np.percentile(car, [25, 75])
    event_days = [row["t0"] for row in events]
    report.extend([
        "### 5.1 樣本描述與圖表",
        "",
        "以下以事件交易日前一日、當日與後一日的累積異常報酬（CAR），觀察分布、分組差異及極端值。",
        "",
        "#### 整體分布",
        "",
        f"{len(car)} 筆事件中有 {sum(car < 0)} 筆 CAR 低於零（{np.mean(car < 0):.1%}）。"
        f"中位數為 **{np.median(car):.2f}%**，平均數為 **{car.mean():.2f}%**，"
        f"中間一半落在 **{q1:.2f}% 至 {q3:.2f}%**。最低值為 "
        f"{events[low_index]['symbol']} 的 **{car[low_index]:.2f}%**，最高值為 **{car.max():.2f}%**。",
        "",
        "全距圖顯示所有事件，中央區間放大 −10% 至 +10% 以呈現零附近的分布。"
        f"區間外有 {sum(abs(car) > 10)} 筆。兩圖的平均數與中位數均使用全樣本計算。",
        "",
        "![整體三日 CAR 的全距與中央區間直方圖](car-distribution.png)",
        "",
        "#### 依事件類型比較",
        "",
        "依 UMD 原始事件類型分組。圖上每個點代表一筆事件，色帶是第 25 至第 75 百分位，"
        "黑線是中位數，金色菱形是平均數。兩個視野都使用各組完整資料計算摘要統計。",
        "",
    ])
    type_groups = [
        (event_type, [row for row in events if row["event_type"] == event_type])
        for event_type in MODELED_EVENT_TYPES
    ]
    append_car_summary(report, type_groups)
    group_medians = {
        label: np.median([row["car_m1_p1_pp"] for row in rows])
        for label, rows in type_groups if rows
    }
    if len(group_medians) > 1:
        lowest_type = min(group_medians, key=group_medians.get)
        report.append(f"目前樣本中，{lowest_type} 組的 CAR 中位數最低。")
    report.extend([
        "各組樣本數差異大，少數極端事件可能明顯拉動小組的平均值，宜搭配中位數和逐筆分布解讀。",
        "",
        "![三種 UMD 事件類型的三日 CAR 分布](car-by-event-type.png)",
        "",
    ])

    filing_groups = [
        ("未找到指定 8-K", [row for row in checked if row["confound_status"] == "no_tagged_8k_found"]),
        ("找到指定 8-K", [row for row in checked if row["confound_status"] == "recorded_8k"]),
    ]
    if all(rows for _, rows in filing_groups):
        report.extend([
            "#### 依同期 SEC 申報查核結果比較",
            "",
            "以同一家公司在三日事件窗內是否有含指定項目的 8-K 或 8-K/A 分組，"
            "觀察不同查核結果的樣本組成及 CAR 分布。",
            "",
        ])
        append_car_summary(report, filing_groups)
        for label, rows in filing_groups:
            if events[low_index] in rows:
                report.append(f"全樣本最低的 {events[low_index]['symbol']} 屬於「{label}」組。")
        report.extend([
            "組間差異可能也反映事件類型、個別極端值與其他同期消息。"
            "「未找到指定 8-K」僅表示在查核範圍內沒有符合條件的申報，"
            "其他申報或新聞仍可能與股價反應有關。",
            "",
            "![依同期指定 8-K 查核結果比較三日 CAR 分布](car-by-8k.png)",
            "",
        ])

    report.extend([
        "#### 依事件交易日觀察",
        "",
        f"事件交易日涵蓋 {min(event_days)} 至 {max(event_days)}。"
        "散點圖依事件類型著色，並標出 CAR 最低的三筆事件。"
        "比較不同時段時，需考量各年度的資料涵蓋期間與樣本數。",
        "",
        "![依事件交易日呈現三日 CAR，並標示最低的三筆事件](car-timeline.png)",
        "",
    ])


def load_analyzed_events():
    originals = study_original_records()
    records = read_csv(DATA / "raw/events.csv")
    record_ids = {row["source_slug"] for row in records}
    if len(record_ids) != len(records):
        raise ValueError("The event file contains duplicate slugs")
    review = read_csv(DATA / "listing_review.csv")
    review_by_slug = {row["source_slug"]: row for row in review}
    if len(review_by_slug) != len(review) or review_by_slug.keys() != originals.keys():
        raise ValueError("The listing review does not account for the original events")
    included_slugs = {row["source_slug"] for row in review
                      if row["analysis_status"] in CAR_SAMPLE_ESTIMATION_MINIMUMS}
    if not included_slugs <= record_ids <= originals.keys():
        raise ValueError("The listing review and CAR sample disagree")
    events = []
    for row in records:
        slug = row["source_slug"]
        original = originals[slug]
        reviewed = review_by_slug[slug]
        status = row.get("analysis_status", INCLUDED_CAR_SAMPLE)
        if status != reviewed["analysis_status"]:
            raise ValueError(f"Event analysis status differs from listing review for {slug}")
        if not row["source_url"] or row["source_url"] not in original.source:
            raise ValueError(f"Original event source differs for {slug}")
        if row["event_type"] != original.event_type:
            raise ValueError(f"Original event type differs for {slug}")
        if any(row[key] != reviewed[key] for key in ("source_url", "announcement_date", "t0")):
            raise ValueError(f"Listing review evidence differs for {slug}")
        if status in CAR_SAMPLE_ESTIMATION_MINIMUMS:
            row["original_reported_date"] = original.reported_date
            events.append(row)
    if not events:
        raise ValueError("The event sample is empty")
    if len({(row["symbol"], row["t0"]) for row in events}) != len(events):
        raise ValueError("The event sample contains duplicate stock sessions")
    prices = {(row["symbol"], row["date"]): float(row["adjusted_close"])
              for row in read_csv(DATA / "prices.csv")}
    days = sorted(day for ticker, day in prices if ticker == "SPY")
    day_index = {day: index for index, day in enumerate(days)}
    for row in events:
        minimum = CAR_SAMPLE_ESTIMATION_MINIMUMS[row.get("analysis_status", INCLUDED_CAR_SAMPLE)]
        row["estimation_n"], row["car_m1_p1_pp"] = market_car(
            row["symbol"], row["t0"], prices, days, day_index, minimum_pairs=minimum
        )
        row["car_next_session_pp"] = None
        next_index = day_index[row["t0"]] + 1
        if next_index < len(days):
            try:
                _, row["car_next_session_pp"] = market_car(
                    row["symbol"], days[next_index], prices, days, day_index, minimum_pairs=minimum
                )
            except ValueError:
                pass

    return events, originals, review, day_index


def render_report(events, originals, review, day_index):
    typed_events = [row for row in events if row["event_type"] in MODELED_EVENT_TYPES]
    financial_events = [row for row in typed_events if all(row.get(key) for key, _ in FINANCIAL)]
    checked = [row for row in events if row.get("confound_status") in {"recorded_8k", "no_tagged_8k_found"}]
    clean = [row for row in checked if row["confound_status"] == "no_tagged_8k_found"]
    main_values = [row["car_m1_p1_pp"] for row in events]
    extreme = max(events, key=lambda row: abs(row["car_m1_p1_pp"]))
    shifted = [row["car_next_session_pp"] for row in events if row["car_next_session_pp"] is not None]
    without_extreme = [row["car_m1_p1_pp"] for row in events if row is not extreme]
    clean_values = [row["car_m1_p1_pp"] for row in clean]
    descriptive = []
    append_exploration(descriptive, events, checked)

    average = [
        "### 5.2 整體平均反應（RQ1）",
        "",
        "| 分析 | N | 平均 CAR（百分點） | 95% 信賴區間 | 左尾 p 值 | 雙尾 p 值 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    mean_row(average, "主分析 `[-1,+1]`", main_values)
    standard_values = [row["car_m1_p1_pp"] for row in events if row["estimation_n"] >= STANDARD_ESTIMATION_MINIMUM]
    original_sample_values = [row["car_m1_p1_pp"] for row in events
                              if row.get("analysis_status", INCLUDED_CAR_SAMPLE) == INCLUDED_CAR_SAMPLE]
    if len(standard_values) < len(main_values):
        mean_row(average, "限估計窗至少 120 筆有效配對", standard_values)
    if len(original_sample_values) < len(main_values):
        mean_row(average, "限原篩選條件", original_sample_values)
    mean_row(average, "事件日往後一個交易日", shifted)
    mean_row(average, f"暫不計入絕對 CAR 最大的事件（{extreme['symbol']}）", without_extreme)
    mean_row(average, "已查核且未找到同期指定 8-K", clean_values)
    groups, clustered_p = overlap_mean_p(events, day_index)
    if clustered_p is not None:
        average.extend([
            "",
            f"依視窗重疊分成 {groups} 群後，主分析的群聚雙尾 p 值為 **{clustered_p:.4f}**。",
        ])
    average.extend([
        "",
        f"同期申報查核涵蓋 {len(checked)} 筆。其中 {len(checked) - len(clean)} 筆在三日視窗內找到指定項目。",
    ])

    type_estimates, type_counts = event_type_regression(typed_events)
    type_results = [
        "### 5.3 事件類型差異（RQ2）",
        "",
        "#### 5.3.1 未調整的組間比較",
        "",
        f"以下比較使用全部 {len(typed_events)} 筆具有 UMD 事件類型的紀錄。",
        "",
        "| 組間比較 | 平均 CAR 差（百分點） | 95% 信賴區間 | Welch 雙尾 p 值 | Holm 校正 p 值 |",
        "|---|---:|---:|---:|---:|",
    ]
    contrasts = welch_contrasts(typed_events)
    adjusted = {}
    previous = 0.0
    for rank, (pair, (_, _, p)) in enumerate(sorted(contrasts.items(), key=lambda item: item[1][2])):
        previous = min(1.0, max(previous, (len(contrasts) - rank) * p))
        adjusted[pair] = previous
    for reference, comparison in combinations(MODELED_EVENT_TYPES, 2):
        pair = (comparison, reference)
        cells = "— | — | — | —"
        if pair in contrasts:
            difference, interval, p = contrasts[pair]
            cells = f"{difference:.2f} | {interval} | {p:.4f} | {adjusted[pair]:.4f}"
        type_results.append(f"| {comparison} − {reference} | {cells} |")
    type_results.extend([
        "",
        "各組平均 CAR 和相對零的檢定如下。這一表的 p 值未作多重比較校正。",
        "",
        "| 事件類型 | N | 平均 CAR（百分點） | 與零比較的雙尾 p 值 |",
        "|---|---:|---:|---:|",
    ])
    for event_type in MODELED_EVENT_TYPES:
        estimate = estimate_cells(type_estimates.get(event_type))
        type_results.append(f"| {event_type} | {type_counts[event_type]} | {estimate} |")

    baseline = regression(financial_events)
    controlled = regression(financial_events, FINANCIAL)
    control_results = [
        "#### 5.3.2 納入財務共變數的迴歸",
        "",
        f"兩個模型都使用同一批 {len(financial_events)} 筆財務資料完整的事件，並以三日 CAR 為應變數。"
        "模型一只納入事件類型。模型二加入事件公開前的對數市值與 P/B 作為共變數。"
        "模型二的事件類型係數表示在對數市值及 P/B 相同的條件下，相對於 Exploitive 的估計 CAR 差距。",
        "",
        "| 變項 | 模型一係數（百分點） | 雙尾 p 值 | 模型二係數（百分點） | 雙尾 p 值 |",
        "|---|---:|---:|---:|---:|",
    ]
    category_terms = [(key, f"{key} − {REFERENCE_EVENT_TYPE}") for key in MODELED_EVENT_TYPES[1:]]
    for key, label in [*category_terms, *FINANCIAL]:
        control_results.append(f"| {label} | {estimate_cells(baseline.get(key))} | {estimate_cells(controlled.get(key))} |")
    control_results.extend([
        "",
        "兩個 OLS 模型皆使用 HC1 穩健標準誤。「—」表示該模型未納入變項或無法估計。",
    ])
    if "Mixed" in baseline and "Mixed" in controlled:
        control_results.extend([
            "",
            f"在相同子樣本中，Mixed 相對於 Exploitive 的估計差距由 {baseline['Mixed'][0]:.2f} "
            f"變為 {controlled['Mixed'][0]:.2f} 個百分點。",
        ])
    if controlled:
        highest_pb = max(financial_events, key=lambda row: float(row["pb_proxy"]))
        sensitivity = regression([row for row in financial_events if row is not highest_pb], FINANCIAL)
        if sensitivity and sensitivity["pb_proxy"][1] is not None:
            control_results.extend([
                "",
                f"暫不計入 P/B 最高的事件（{highest_pb['symbol']}，P/B 為 {float(highest_pb['pb_proxy']):.2f}）後，"
                f"P/B 係數的雙尾 p 值為 {sensitivity['pb_proxy'][1]:.4f}。",
            ])

    flow_counts = Counter(row["analysis_status"] for row in review)
    flow = ["| 篩選狀態 | 筆數 |", "|---|---:|", f"| 原始匯出 | {len(originals):,} |"]
    for status in dict.fromkeys((*REVIEW_LABELS, *flow_counts)):
        if flow_counts[status]:
            flow.append(f"| {REVIEW_LABELS.get(status, status)} | {flow_counts[status]:,} |")
    reported_dates = [record.reported_date for record in originals.values() if record.reported_date]
    event_days = [row["t0"] for row in events]
    events_by_year = Counter(day[:4] for day in event_days)

    overall = mean_test(main_values)
    abstract_results = discussion_average = "現有樣本的整體平均反應無法取得有效的 t 檢定。"
    conclusion_average = abstract_results
    if overall:
        mean, two_tail, left_tail = overall
        abstract_results = (
            f"主分析平均 CAR 為 **{mean:.2f} 個百分點**"
            f"（左尾 p = {left_tail:.4f}，雙尾 p = {two_tail:.4f}）。"
        )
        evidence = "在 5% 水準下支持 H1" if left_tail < 0.05 else "在 5% 水準下對 H1 的證據有限"
        discussion_average = f"主分析的單樣本左尾檢定{evidence}。"
        conclusion_average = f"主分析估計平均 CAR 為 {mean:.2f} 個百分點，單樣本左尾檢定{evidence}。"
        if shifted and without_extreme and clean_values:
            discussion_average += (
                f"依序改用順延一日、暫不計入 {extreme['symbol']}、限於未找到指定同期申報的樣本時，"
                f"平均 CAR 分別為 {np.mean(shifted):.2f}、{np.mean(without_extreme):.2f}、"
                f"{np.mean(clean_values):.2f} 個百分點。這些規格反映事件日期、極端觀測與同期消息對估計的影響。"
            )
        shifted_test = mean_test(shifted)
        if left_tail < 0.05 and shifted_test is not None and shifted_test[2] >= 0.05:
            discussion_average += f"事件日順延一日後，左尾 p 值為 {shifted_test[2]:.4f}，未達 5% 顯著水準。"
            conclusion_average += "事件日順延一日後，負向反應的證據轉弱。"
        sensitivity_tests = [shifted_test, mean_test(without_extreme), mean_test(clean_values)]
        if left_tail < 0.05 and all(test is not None and test[2] >= 0.05 for test in sensitivity_tests):
            conclusion_average += "三項敏感度分析的左尾檢定均未達 5% 顯著水準。"
    if not adjusted:
        type_summary = "目前組別樣本不足以估計組間差值。"
    elif any(p < 0.05 for p in adjusted.values()):
        type_summary = "至少一組平均 CAR 差異在 Holm 校正後達 5% 顯著水準。"
    else:
        type_summary = "可估計的組間比較在 Holm 校正後均未達 5% 顯著水準。"
    lowest_type = min(type_estimates, key=lambda label: type_estimates[label][0], default=None)
    discussion_types = type_summary
    if lowest_type:
        lowest_mean = type_estimates[lowest_type][0]
        discussion_types = f"樣本中 {lowest_type} 組的平均 CAR 最低，為 {lowest_mean:.2f} 個百分點。{type_summary}"
    summary = f"{conclusion_average}{type_summary}公開時點、同期消息與估計精確度都會影響結果的解讀。"
    return Template(REPORT_TEMPLATE.read_text(encoding="utf-8")).substitute(
        event_count=len(events),
        symbol_count=len({row["symbol"] for row in events}),
        abstract_results=abstract_results + type_summary,
        previous_source_file=PREVIOUS_EXPORT.relative_to(ROOT).as_posix(),
        source_file=ORIGINAL_EXPORT.relative_to(ROOT).as_posix(),
        original_count=f"{len(originals):,}",
        reported_dates=f"{min(reported_dates)} 至 {max(reported_dates)}" if reported_dates else "無可用日期",
        sample_flow="\n".join(flow),
        event_dates=f"{min(event_days)} 至 {max(event_days)}",
        events_by_year="、".join(f"{year} 年 {count} 筆" for year, count in sorted(events_by_year.items())),
        descriptives="\n".join(descriptive).rstrip(),
        average_results="\n".join(average),
        type_results="\n".join(type_results),
        control_results="\n".join(control_results),
        discussion_average=discussion_average,
        discussion_types=discussion_types,
        financial_missing=len(typed_events) - len(financial_events),
        summary=summary,
    ).rstrip() + "\n"


def main(export_event_results=False):
    events, originals, review, day_index = load_analyzed_events()
    report = render_report(events, originals, review, day_index)
    output = ROOT / "output"
    output.mkdir(exist_ok=True)
    (output / "original").mkdir(exist_ok=True)
    (output / "original/report.md").write_text(report.replace("](../", "](../../"), encoding="utf-8")
    if export_event_results:
        fields = ("source_slug", "symbol", "t0", "original_reported_date",
                  "estimation_n", "car_m1_p1_pp", "car_next_session_pp")
        with (output / "original/event_results.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(events)
    print(f"Analyzed {len(events)} events across {len({row['symbol'] for row in events})} stock symbols.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event-results", action="store_true", help="Also export event-level CAR for auditing.")
    parser.add_argument("--original", action="store_true", help="Rebuild only the original 192-event report")
    args = parser.parse_args()
    if args.original:
        main(export_event_results=args.event_results)
    else:
        from analysis.v4 import pooled_rq
        pooled_rq.main()
