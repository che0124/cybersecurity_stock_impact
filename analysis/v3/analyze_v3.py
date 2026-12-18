"""v3：營運影響事件的股價反應（依 analysis_plan.md）。

只讀取 main 的資料與 inputs/，不寫入 data/ 或 output/（repo 根目錄）。
CAR 由 analyze.load_analyzed_events() 計算，與 main 報告相同。

    python analysis/v3/analyze_v3.py
輸出：analysis/v3/output/events_v3.csv、summary_v3.json
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = HERE / "output"
AUDIT = HERE / "inputs" / "audited_events.csv"
AUDIT_SHA = "439354b4047ae578c85a9e8aaef17a5d8172f93e2882d5c91dff8d8c60c4f38b"
sys.path.insert(0, str(ROOT))
import analyze  # noqa: E402

OPIMPACT_TYPES = {"Disruptive", "Mixed"}
STRICT_DATES = {"exact", "session-supported"}
UMD_FIELDS = ("event_subtype", "motive", "actor_type", "industry", "magnitude", "duration", "scope", "description")
CLUSTER_MINIMUM = 10


# ---------------------------------------------------------------- 資料

def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def load_umd():
    """slug -> UMD 原始欄位；12 月版覆蓋 11 月版（與 main 相同的取捨）。"""
    rows = {}
    for path in (analyze.PREVIOUS_EXPORT, analyze.ORIGINAL_EXPORT):
        for r in analyze.read_csv(path):
            rows[r["slug"]] = r
    return rows


def load_audit(path=AUDIT, expected_sha=AUDIT_SHA):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != expected_sha:
        raise ValueError(f"audited_events.csv changed: {digest}")
    rows = [r for r in read(path) if r["eligibility"] == "confirmed"]
    slugs = [r["source_slug"] for r in rows]
    if len(slugs) != len(set(slugs)):
        raise ValueError("duplicate slug in audit package")
    return {r["source_slug"]: r for r in rows}


def num(value):
    try:
        return float(value) if value not in ("", None) else None
    except ValueError:
        return None


def build_events(events, umd, audit):
    """一事件一列；所有事件必須在 UMD 匯出中找得到。"""
    out = []
    for e in events:
        slug = e["source_slug"]
        if slug not in umd:
            raise ValueError(f"{slug}: not in UMD exports")
        u, a = umd[slug], audit.get(slug)
        ops = a["operations_first"] if a else ""
        if ops not in {"", "Y", "N", "U"}:
            raise ValueError(f"{slug}: bad operations_first {ops!r}")
        out.append({
            "source_slug": slug, "symbol": e["symbol"], "issuer_id": (e.get("cik") or e["symbol"]).lstrip("0"),
            "t0": e["t0"], "analysis_status": e["analysis_status"], "event_type": e["event_type"],
            "opimpact": int(e["event_type"] in OPIMPACT_TYPES),
            "operations_first": ops or None,
            "audit_t0": a["t0"] if a else None, "audit_date_status": a["date_status"] if a else None,
            "audit_symbol_matches": bool(a) and a["symbol"] == e["symbol"],
            "confound_status": e.get("confound_status", ""),
            "ln_market_cap": num(e.get("ln_market_cap_proxy")), "pb": num(e.get("pb_proxy")),
            "car_pp": e["car_m1_p1_pp"], "car_next_pp": e.get("car_next_session_pp"),
            "estimation_n": e["estimation_n"],
            **{f"umd_{k}": u.get(k, "") for k in UMD_FIELDS},
        })
    slugs = [r["source_slug"] for r in out]
    if len(slugs) != len(set(slugs)):
        raise ValueError("duplicate slug in events")
    return out


def load_market():
    prices = {(r["symbol"], r["date"]): float(r["adjusted_close"]) for r in analyze.read_csv(analyze.DATA / "prices.csv")}
    days = sorted(day for ticker, day in prices if ticker == "SPY")
    return prices, days, {d: i for i, d in enumerate(days)}


def attach_audit_date_car(rows, market):
    """日期規則敏感度：查核日期嚴格、代號一致且與 main 不同者，改用查核日期重算 CAR。"""
    prices, days, index = market
    changed = []
    for r in rows:
        r["car_auditdate_pp"] = r["car_pp"]
        if (r["audit_t0"] and r["audit_date_status"] in STRICT_DATES and r["audit_symbol_matches"]
                and r["audit_t0"] != r["t0"]):
            if r["audit_t0"] not in index:
                raise ValueError(f"{r['source_slug']}: audit t0 {r['audit_t0']} not a trading day")
            try:
                _, r["car_auditdate_pp"] = analyze.market_car(r["symbol"], r["audit_t0"], prices, days, index,
                                                              minimum_pairs=analyze.STANDARD_ESTIMATION_MINIMUM)
                changed.append(r["source_slug"])
            except ValueError:
                r["car_auditdate_pp"] = None
    return changed


# ---------------------------------------------------------------- 統計

def cluster_ids(rows, index):
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    centers = [index[r["t0"]] for r in rows]
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if rows[i]["issuer_id"] == rows[j]["issuer_id"] or abs(centers[i] - centers[j]) <= 2:
                parent[find(i)] = find(j)
    return [find(i) for i in range(len(rows))]


def mean_summary(rows, index, key="car_pp"):
    data = [r for r in rows if r.get(key) is not None]
    v = np.array([r[key] for r in data], dtype=float)
    out = {"n": len(v)}
    if len(v) < 2:
        return out
    mean, sd = float(v.mean()), float(v.std(ddof=1))
    t = stats.ttest_1samp(v, 0)
    half = stats.t.ppf(0.975, len(v) - 1) * sd / math.sqrt(len(v))
    out.update({"mean_pp": mean, "median_pp": float(np.median(v)), "sd_pp": sd, "negative": int((v < 0).sum()),
                "ci95_pp": [mean - half, mean + half], "p_two_sided": float(t.pvalue)})
    groups = cluster_ids(data, index)
    g = len(set(groups))
    out["cluster_count"], out["cluster_ci95_pp"], out["cluster_p_two_sided"] = g, None, None
    if g >= CLUSTER_MINIMUM:
        scores = Counter()
        for k, x in zip(groups, v):
            scores[k] += x - mean
        se = math.sqrt(sum(s * s for s in scores.values()) * g / (g - 1)) / len(v)
        q = stats.t.ppf(0.975, g - 1) * se
        out["cluster_ci95_pp"] = [mean - q, mean + q]
        out["cluster_p_two_sided"] = float(2 * stats.t.sf(abs(mean / se), g - 1))
    return out


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    out = {"n_a": len(a), "n_b": len(b)}
    if len(a) < 2 or len(b) < 2:
        return out
    t = stats.ttest_ind(a, b, equal_var=False)
    ci = t.confidence_interval()
    out.update({"mean_a_pp": float(a.mean()), "mean_b_pp": float(b.mean()),
                "median_a_pp": float(np.median(a)), "median_b_pp": float(np.median(b)),
                "difference_pp": float(a.mean() - b.mean()), "welch_ci95_pp": [float(ci.low), float(ci.high)],
                "welch_p_two_sided": float(t.pvalue),
                "rank_sum_p_two_sided": float(stats.mannwhitneyu(a, b, alternative="two-sided").pvalue)})
    return out


def ols_hc1(y, columns, names):
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y))] + [np.asarray(c, float) for c in columns])
    n, k = X.shape
    if n <= k:
        return {"n": n, "error": "too few observations"}
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    bread = np.linalg.inv(X.T @ X)
    cov = bread @ (X.T * resid ** 2) @ X @ bread * n / (n - k)
    se = np.sqrt(np.diag(cov))
    p = 2 * stats.t.sf(np.abs(beta / se), n - k)
    return {"n": int(n), "coefficients": {name: {"coef_pp": float(b), "se": float(s), "p_two_sided": float(q)}
                                          for name, b, s, q in zip(["intercept"] + names, beta, se, p)}}


def holm(pvalues):
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def contrast(rows, in_a, in_b, key="car_pp", dummy="treat"):
    a = [r for r in rows if in_a(r) and r.get(key) is not None]
    b = [r for r in rows if in_b(r) and r.get(key) is not None]
    out = welch([r[key] for r in a], [r[key] for r in b])
    full = [r for r in a + b if r["ln_market_cap"] is not None and r["pb"] is not None]
    out["ols_with_size_pb"] = ols_hc1([r[key] for r in full],
                                      [[in_a(r) for r in full], [r["ln_market_cap"] for r in full],
                                       [r["pb"] for r in full]], [dummy, "ln_market_cap", "pb"])
    return out


def is_op(r):
    return r["opimpact"] == 1


def is_exp(r):
    return r["event_type"] == "Exploitive"


def is_y(r):
    return r["operations_first"] == "Y"


def is_n(r):
    return r["operations_first"] == "N"


def drop_extremes(rows, k, key="car_pp"):
    return sorted([r for r in rows if r.get(key) is not None], key=lambda r: -abs(r[key]))[k:]


def short(c):
    return {k: c.get(k) for k in ("n_a", "n_b", "mean_a_pp", "mean_b_pp", "difference_pp", "welch_ci95_pp",
                                  "welch_p_two_sided")}


def robustness(rows):
    specs = {
        "baseline": (rows, "car_pp"),
        "exclude_recorded_8k": ([r for r in rows if r["confound_status"] != "recorded_8k"], "car_pp"),
        "drop_top1_abs_car": (drop_extremes(rows, 1), "car_pp"),
        "drop_top2_abs_car": (drop_extremes(rows, 2), "car_pp"),
        "drop_top3_abs_car": (drop_extremes(rows, 3), "car_pp"),
        "next_session_car": (rows, "car_next_pp"),
        "only_included_car_sample": ([r for r in rows if r["analysis_status"] == analyze.INCLUDED_CAR_SAMPLE],
                                     "car_pp"),
        "audit_date_rule": (rows, "car_auditdate_pp"),
    }
    return {name: {"RQ2a_opimpact_vs_exploitive": short(contrast(sub, is_op, is_exp, key)),
                   "RQ2b_Y_vs_N": short(contrast(sub, is_y, is_n, key))}
            for name, (sub, key) in specs.items()}


# ---------------------------------------------------------------- Phase 2：嚴重度（探索性）

SEVERITY = HERE / "coding" / "severity_coded.csv"
SEVERITY_SHA = "2e8fd1468f0f39269dbdf7173ac13a37c6db150cd292aa7405c9fb2ebfe0e997"
DEPENDENT_INDUSTRIES = ("manufacturing", "health care", "transportation and warehousing", "retail trade",
                        "wholesale trade")
DOWNTIME_RANK = {"le1d": 1, "2to7d": 2, "gt7d": 3}


def attach_severity(rows, path=SEVERITY, expected_sha=SEVERITY_SHA):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != expected_sha:
        raise ValueError(f"severity_coded.csv changed after freeze: {digest}")
    coded = {r["source_slug"]: r for r in read(path)}
    op_slugs = {r["source_slug"] for r in rows if is_op(r)}
    if set(coded) != op_slugs:
        raise ValueError("severity coding must cover exactly the operational-impact events")
    for r in rows:
        industry = r["umd_industry"].lower()
        r["dependent_industry"] = int(any(industry.startswith(k) for k in DEPENDENT_INDUSTRIES))
        c = coded.get(r["source_slug"], {})
        for k in ("downtime", "core_halt", "ransomware", "entity_level"):
            r[k] = c.get(k)
    return coded


def split(rows, name, test):
    a = [r["car_pp"] for r in rows if test(r) is True]
    b = [r["car_pp"] for r in rows if test(r) is False]
    return {"split": name, **short(welch(a, b))}


def severity_analysis(rows, index):
    op = [r for r in rows if is_op(r)]
    splits = [
        split(op, "core_halt Y vs N/U", lambda r: r["core_halt"] == "Y"),
        split(op, "downtime gt7d vs le7d (known only)",
              lambda r: None if r["downtime"] == "unknown" else r["downtime"] == "gt7d"),
        split(op, "entity issuer vs subsidiary", lambda r: r["entity_level"] == "issuer"),
        split(op, "ransomware Y vs N", lambda r: r["ransomware"] == "Y"),
        split(op, "dependent industry vs other", lambda r: r["dependent_industry"] == 1),
    ]
    known = [r for r in op if r["downtime"] in DOWNTIME_RANK]
    rho = stats.spearmanr([DOWNTIME_RANK[r["downtime"]] for r in known], [r["car_pp"] for r in known])
    core_issuer = lambda r: is_op(r) and r["entity_level"] == "issuer" and r["core_halt"] == "Y"  # noqa: E731
    return {
        "n_opimpact": len(op),
        "codes": {k: dict(Counter(r[k] for r in op)) for k in ("downtime", "core_halt", "ransomware",
                                                                "entity_level", "dependent_industry")},
        "splits_within_opimpact": splits,
        "spearman_downtime_vs_car": {"n": len(known), "rho": float(rho.statistic), "p_two_sided": float(rho.pvalue)},
        "issuer_core_halt_vs_exploitive": {
            **short(contrast(rows, core_issuer, is_exp)),
            "excluding_recorded_8k": short(contrast([r for r in rows if r["confound_status"] != "recorded_8k"],
                                                    core_issuer, is_exp)),
        },
        "issuer_core_halt_group": mean_summary([r for r in rows if core_issuer(r)], index),
    }


ITEMS = HERE / "inputs" / "opimpact_8k_items.csv"


def earnings_check(rows, index):
    """營運影響組中同期 8-K 的申報項目（人工查證）。只排除確認含 Item 2.02 的事件；
    Exploitive 組的 8-K 項目未逐筆查證，比較時保守地排除其全部 recorded_8k。"""
    items = {r["source_slug"]: r for r in read(ITEMS)}
    op_8k = {r["source_slug"] for r in rows if is_op(r) and r["confound_status"] == "recorded_8k"}
    if set(items) != op_8k:
        raise ValueError("opimpact_8k_items.csv must cover exactly the opimpact events with recorded_8k")
    earn = {s for s, r in items.items() if r["earnings_202"] == "1"}
    op_clean = lambda r: is_op(r) and r["source_slug"] not in earn  # noqa: E731
    exp_clean = lambda r: is_exp(r) and r["confound_status"] != "recorded_8k"  # noqa: E731
    return {
        "opimpact_recorded_8k_n": len(op_8k), "opimpact_item_202_n": len(earn),
        "opimpact_item_202_group": mean_summary([r for r in rows if r["source_slug"] in earn], index),
        "opimpact_excl_item202_vs_exploitive_excl_recorded8k": short(contrast(rows, op_clean, exp_clean)),
        "Y_excl_item202_vs_N_excl_recorded8k": short(contrast(
            rows, lambda r: is_y(r) and r["source_slug"] not in earn,
            lambda r: is_n(r) and r["confound_status"] != "recorded_8k")),
    }


# ---------------------------------------------------------------- 主程式

EVENT_COLUMNS = ["source_slug", "symbol", "issuer_id", "t0", "analysis_status", "event_type", "opimpact",
                 "operations_first", "audit_t0", "audit_date_status", "confound_status", "ln_market_cap", "pb",
                 "estimation_n", "car_pp", "car_next_pp", "car_auditdate_pp",
                 "umd_event_subtype", "umd_motive", "umd_actor_type", "umd_industry",
                 "dependent_industry", "downtime", "core_halt", "ransomware", "entity_level"]


def run(output=OUTPUT):
    events, _, _, index = analyze.load_analyzed_events()
    rows = build_events(events, load_umd(), load_audit())
    market = load_market()
    changed = attach_audit_date_car(rows, market)
    attach_severity(rows)
    rq2a, rq2b = contrast(rows, is_op, is_exp, dummy="opimpact"), contrast(rows, is_y, is_n, dummy="Y")
    adj = holm([rq2a["welch_p_two_sided"], rq2b["welch_p_two_sided"]])
    summary = {
        "inputs": {"head_events_sha256": hashlib.sha256((analyze.DATA / "raw/events.csv").read_bytes()).hexdigest(),
                   "prices_sha256": hashlib.sha256((analyze.DATA / "prices.csv").read_bytes()).hexdigest(),
                   "audit_sha256": AUDIT_SHA, "severity_sha256": SEVERITY_SHA,
                   "method": "main analyze.load_analyzed_events(): SPY market model, CAR[-1,+1] pp"},
        "sample": {"n": len(rows), "event_type": dict(Counter(r["event_type"] for r in rows)),
                   "operations_first": dict(Counter(r["operations_first"] or "missing" for r in rows)),
                   "confound_status": dict(Counter(r["confound_status"] for r in rows)),
                   "audit_date_changed_n": len(changed),
                   "audit_date_unavailable": [r["source_slug"] for r in rows if r["car_auditdate_pp"] is None]},
        "H1": mean_summary(rows, index),
        "groups_by_type": {t: mean_summary([r for r in rows if r["event_type"] == t], index)
                           for t in ("Exploitive", "Disruptive", "Mixed")},
        "groups_opimpact": {"opimpact": mean_summary([r for r in rows if is_op(r)], index),
                            "exploitive": mean_summary([r for r in rows if is_exp(r)], index)},
        "groups_operations_first": {g: mean_summary([r for r in rows if r["operations_first"] == g], index)
                                    for g in "YNU"},
        "RQ2a_opimpact_vs_exploitive": rq2a,
        "RQ2b_Y_vs_N": rq2b,
        "holm_adjusted_p": {"RQ2a": adj[0], "RQ2b": adj[1]},
        "descriptive": {
            "disruptive_vs_exploitive": short(contrast(rows, lambda r: r["event_type"] == "Disruptive", is_exp)),
            "mixed_vs_exploitive": short(contrast(rows, lambda r: r["event_type"] == "Mixed", is_exp)),
            "crosstab_type_by_operations": {f"{t}|{o}": sum(1 for r in rows if r["event_type"] == t
                                                             and (r["operations_first"] or "missing") == o)
                                            for t in ("Exploitive", "Disruptive", "Mixed")
                                            for o in ("Y", "N", "U", "missing")},
        },
        "robustness": robustness(rows),
        "severity_exploratory": severity_analysis(rows, index),
        "earnings_overlap_check": earnings_check(rows, index),
        "opimpact_by_confound": {
            k: mean_summary([r for r in rows if is_op(r) and r["confound_status"] == k], index)
            for k in ("recorded_8k", "no_tagged_8k_found")},
    }
    output.mkdir(parents=True, exist_ok=True)
    with (output / "events_v3.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EVENT_COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["t0"], r["source_slug"])))
    (output / "summary_v3.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows, summary


if __name__ == "__main__":
    _, s = run()
    a, b = s["RQ2a_opimpact_vs_exploitive"], s["RQ2b_Y_vs_N"]
    print(json.dumps({"n": s["H1"]["n"], "H1_mean": s["H1"]["mean_pp"],
                      "RQ2a": [a["n_a"], a["n_b"], a.get("difference_pp"), a.get("welch_ci95_pp")],
                      "RQ2b": [b["n_a"], b["n_b"], b.get("difference_pp"), b.get("welch_ci95_pp")],
                      "holm": s["holm_adjusted_p"]}, indent=2))
