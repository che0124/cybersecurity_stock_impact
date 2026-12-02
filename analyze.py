"""Rebuild the US event study from the curated events and observed prices."""

import argparse
import csv
import math
import re
from pathlib import Path
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ORIGINAL_EXPORT = ROOT / "cyber_events_2026-11-13.csv"
REFERENCE_EVENT_TYPE = "Exploitive"
MODELED_EVENT_TYPES = (REFERENCE_EVENT_TYPE, "Disruptive", "Mixed")
FINANCIAL = (("ln_market_cap_proxy", "估算市值（自然對數）"), ("pb_proxy", "估算股價淨值比"))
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


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle), [])
        handle.seek(0)
        if header == [key.strip() for key in header]:
            return list(csv.DictReader(handle))

        # Curated tables can also be saved as padded CSV with quoted cells.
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


def market_car(symbol, t0, prices, days, day_index):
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
    if len(sample) < 120 or any(offset not in pairs for offset in (-1, 0, 1)):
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
        report.append(f"| {label} | {len(values)} | {mean:.4f} | {left_tail:.4f} | {two_tail:.4f} |")
    else:
        report.append(f"| {label} | {len(values)} | — | — | — |")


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


def main(export_event_results=False):
    originals = original_records(ORIGINAL_EXPORT)
    events = read_csv(DATA / "events.csv")
    if not events:
        raise ValueError("The event sample is empty")
    if len({row["source_slug"] for row in events}) != len(events):
        raise ValueError("The event sample contains duplicate slugs")
    if len({(row["symbol"], row["t0"]) for row in events}) != len(events):
        raise ValueError("The event sample contains duplicate stock sessions")
    review = read_csv(DATA / "listing_review.csv")
    review_by_slug = {row["source_slug"]: row for row in review}
    if len(review_by_slug) != len(review) or review_by_slug.keys() != originals.keys():
        raise ValueError("The listing review does not account for the original events")
    included_slugs = {row["source_slug"] for row in review
                      if row["analysis_status"] == "included_car_sample"}
    if included_slugs != {row["source_slug"] for row in events}:
        raise ValueError("The listing review and CAR sample disagree")
    prices = {(row["symbol"], row["date"]): float(row["adjusted_close"])
              for row in read_csv(DATA / "prices.csv")}
    days = sorted(day for ticker, day in prices if ticker == "SPY")
    day_index = {day: index for index, day in enumerate(days)}
    for row in events:
        slug = row["source_slug"]
        original = originals[slug]
        if not row["source_url"] or row["source_url"] not in original.source:
            raise ValueError(f"Original event source differs for {slug}")
        if row["event_type"] != original.event_type:
            raise ValueError(f"Original event type differs for {slug}")
        if any(row[key] != review_by_slug[slug][key]
               for key in ("source_url", "announcement_date", "t0")):
            raise ValueError(f"Listing review evidence differs for {slug}")
        row["original_reported_date"] = original.reported_date
        row["estimation_n"], row["car_m1_p1_pp"] = market_car(
            row["symbol"], row["t0"], prices, days, day_index
        )
        row["car_next_session_pp"] = None
        next_index = day_index[row["t0"]] + 1
        if next_index < len(days):
            try:
                _, row["car_next_session_pp"] = market_car(
                    row["symbol"], days[next_index], prices, days, day_index
                )
            except ValueError:
                pass

    n = len(events)
    symbols = len({row["symbol"] for row in events})
    typed_events = [row for row in events if row["event_type"] in MODELED_EVENT_TYPES]
    financial_events = [row for row in typed_events if all(row.get(key) for key, _ in FINANCIAL)]
    unresolved = sum(row["analysis_status"] == "issuer_mapping_unresolved" for row in review)
    unmatched = sum(row["analysis_status"] == "no_direct_match" for row in review)
    checked = [row for row in events if row.get("confound_status") in
               {"recorded_8k", "no_tagged_8k_found"}]
    clean = [row for row in checked if row["confound_status"] == "no_tagged_8k_found"]
    main_values = [row["car_m1_p1_pp"] for row in events]
    extreme = max(events, key=lambda row: abs(row["car_m1_p1_pp"]))
    report = [
        "# 美國上市公司資安事件與短期股價反應",
        "",
        f"從 University of Maryland Cyber Events Database（UMD）的 {len(originals):,} 筆原始紀錄中，"
        f"目前有 {n} 筆事件（{symbols} 個美股代號）納入三日異常報酬分析。"
        f"股票比對表另有 {unresolved:,} 筆待確認發行公司，以及 {unmatched:,} 筆無直接名稱匹配，"
        "這些紀錄仍可能包含合格事件。",
        "",
        "## RQ1｜資安事件公開前後，平均異常報酬是否為負？",
        "",
        "以整理後的公開報導或公告日作為事件日，休市則順延到下一個 SPY 交易日。"
        "同一股票在同一事件日僅納入一筆。用事件日前第 250 至第 31 個交易日的個股與 SPY 日報酬估計市場模型，"
        "至少需要 120 筆有效配對。累積異常報酬（CAR）加總事件日前一日、當日與後一日的異常報酬。",
        "",
        "主分析採三日 CAR。同表列出三項敏感度檢查，分別檢查事件日順延、單筆極端值和同期申報。",
        "",
        "| 分析 | N | 平均 CAR（百分點） | 左尾 p 值 | 雙尾 p 值 |",
        "|---|---:|---:|---:|---:|",
    ]
    mean_row(report, "主分析 `[-1,+1]`", main_values)
    mean_row(report, "事件日往後一個交易日",
             [row["car_next_session_pp"] for row in events if row["car_next_session_pp"] is not None])
    mean_row(report, f"暫不計入絕對 CAR 最大的事件（{extreme['symbol']}）",
             [row["car_m1_p1_pp"] for row in events if row is not extreme])
    mean_row(report, "已查核且未找到同期指定 8-K", [row["car_m1_p1_pp"] for row in clean])
    report.append("")
    groups, clustered_p = overlap_mean_p(events, day_index)
    if clustered_p is not None:
        report.extend([
            f"依三日視窗重疊情形將事件分成 {groups} 群後，主分析的群聚雙尾 p 值為 **{clustered_p:.4f}**。",
            "",
        ])
    report.extend([
        f"同期 SEC 申報查核涵蓋 {len(checked)} 筆事件，其中 {len(checked) - len(clean)} 筆於三日視窗內"
        "找到含 1.01、2.01、2.02、2.05 或 5.02 項的 8-K 或 8-K/A。"
        "財報、6-K、新聞稿及其他同期消息仍可能影響股價。",
        "",
        "## RQ2｜三種資安事件的平均三日 CAR 是否偏離零？",
        "",
        f"以三日 CAR 為依變數，納入主樣本中具備三種 UMD 原始 `event_type` 之一的 {len(typed_events)} 筆事件。"
        "使用無截距的橫斷面 OLS 迴歸，為 Exploitive、Disruptive 和 Mixed 各設一個指標。"
        "每個係數就是該組的平均三日 CAR。",
        "",
        "| 事件類型 | 筆數 | 平均 CAR（百分點） | 與零比較的雙尾 p 值 |",
        "|---|---:|---:|---:|",
    ])
    type_estimates, type_counts = event_type_regression(typed_events)
    for event_type in MODELED_EVENT_TYPES:
        estimate = estimate_cells(type_estimates.get(event_type))
        report.append(f"| {event_type} | {type_counts[event_type]} | {estimate} |")
    report.extend([
        "",
        "雙尾 p 值以 HC1 異質變異穩健標準誤計算，檢定各組的平均 CAR 是否等於零。"
        "以下按個別檢定的 5% 門檻解讀，p 值未做多重比較校正。",
        "",
    ])
    tested = [(key, coefficient, p) for key, (coefficient, p) in type_estimates.items() if p is not None]
    if tested:
        interpretation = []
        nonsignificant = []
        for key, coefficient, p in tested:
            if p < 0.05:
                direction = "低於" if coefficient < 0 else "高於"
                interpretation.append(f"{key} 組的平均 CAR 顯著{direction}零（N={type_counts[key]}，p={p:.4f}）。")
            else:
                nonsignificant.append(key)
        if nonsignificant:
            interpretation.append(f"{'、'.join(nonsignificant)} 組的平均 CAR 與零的差異未達 5% 顯著水準。")
        report.extend([
            "".join(interpretation) + "解讀分組結果時須考量各組的樣本數。",
            "",
        ])
    if len(typed_events) != n:
        report.extend([f"另有 {n - len(typed_events)} 筆事件類型未定或缺值。", ""])

    report.extend([
        "## RQ3｜事件前財務特徵與三日異常報酬有何關聯？",
        "",
        f"以事件類型、事件前估算市值與股價淨值比（P/B）皆有資料的 {len(financial_events)} 筆事件估計。"
        "迴歸同時納入對數市值及 P/B，並控制事件類型。",
        "",
        "| 財務變數 | 係數（百分點） | 雙尾 p 值 |",
        "|---|---:|---:|",
    ])
    financial_estimates = regression(financial_events, FINANCIAL)
    for key, label in FINANCIAL:
        report.append(f"| {label} | {estimate_cells(financial_estimates.get(key))} |")
    report.extend([
        "",
        "係數表示其他變數固定時，該財務變數增加一單位所對應的三日 CAR 差異。"
        "p 值以 HC1 異質變異穩健標準誤計算。",
    ])
    if not type_estimates or not financial_estimates:
        report.extend(["", "樣本不足或解釋變數無法獨立估計的模型以「—」表示。"])
    if financial_estimates:
        highest_pb = max(financial_events, key=lambda row: float(row["pb_proxy"]))
        sensitivity = regression([row for row in financial_events if row is not highest_pb], FINANCIAL)
        if sensitivity and sensitivity["pb_proxy"][1] is not None:
            report.extend([
                "",
                f"暫不計入 P/B 最高的事件（{highest_pb['symbol']}，P/B 為 {float(highest_pb['pb_proxy']):.2f}）後，"
                f"P/B 係數的雙尾 p 值為 {sensitivity['pb_proxy'][1]:.4f}。",
            ])
    report.extend([
        "",
        "## 解讀限制",
        "",
        "- 首次公開日期與盤後發布時點仍待逐筆覆核。",
        f"- RQ2 樣本中有 {len(typed_events) - len(financial_events)} 筆缺少至少一項財務欄位。"
        "市值由事件前一交易日的未調整收盤價乘以當時已公開的普通股股數估算，P/B 另使用當時已公開的正股東權益。",
        "- 研究結果適用於目前可比對且有足夠行情的事件。事件時點、樣本篩選及同期公司消息限制因果推論。",
        "",
    ])
    output = ROOT / "output"
    output.mkdir(exist_ok=True)
    (output / "report.md").write_text("\n".join(report), encoding="utf-8")
    if export_event_results:
        fields = ("source_slug", "symbol", "t0", "original_reported_date",
                  "estimation_n", "car_m1_p1_pp", "car_next_session_pp")
        with (output / "event_results.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(events)
    print(f"Analyzed {n} events across {symbols} stock symbols.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event-results", action="store_true", help="Also export event-level CAR for auditing.")
    main(export_event_results=parser.parse_args().event_results)
