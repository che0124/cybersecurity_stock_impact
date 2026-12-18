"""T6.2：v4 主要分析（操作定義見 docs/tasks_v4.md T6.2，在計算新事件 CAR 前寫定）。

    python analysis/v4/analyze_v4.py --main-only   # 只用 main 期間驗證程式（重現 v3），不計算任何新事件的 CAR
    python analysis/v4/analyze_v4.py               # 執行一次 → output/events_car_v4.csv、output/summary_v4.json

CAR 一律由 main analyze.market_car 計算。main 的檔案只讀。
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

V4 = Path(__file__).resolve().parent
ROOT = V4.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis" / "v3"))
import analyze  # noqa: E402
import analyze_v3 as v3  # noqa: E402

OUT = V4 / "output"
MERGED = V4 / "merged_v4.csv"
MERGED_SHA = "16b539c33643d359a46f5b7ffa15f7f0938e6bccd8a25c0f85ab4cbcf4438af1"
MIN_PAIRS = analyze.STANDARD_ESTIMATION_MINIMUM


# ---------------------------------------------------------------- 資料

def num(v):
    return float(v) if v not in ("", None) else None


def load_merged():
    digest = hashlib.sha256(MERGED.read_bytes()).hexdigest()
    if digest != MERGED_SHA:
        raise ValueError(f"merged_v4.csv changed: {digest}")
    rows = v3.read(MERGED)
    for r in rows:
        r["opimpact"] = int(r["opimpact"]) if r["opimpact"] != "" else None
        r["issuer_id"] = (r["cik"] or r["symbol"]).lstrip("0")
        r["ln_market_cap"], r["pb"] = num(r["ln_market_cap_final"]), num(r["pb_final"])
        r["year"] = r["t0"][:4]
    return rows


def market():
    """新期間的行情與交易日曆（SPY 由 prices_v4 提供；與 main 的 SPY 重疊日期一致性在 T3.1 已驗證）。"""
    prices = {(r["symbol"], r["date"]): float(r["adjusted_close"]) for r in v3.read(V4 / "prices" / "prices_v4.csv")}
    days = sorted(d for s, d in prices if s == "SPY")
    return prices, days, {d: i for i, d in enumerate(days)}


def try_car(symbol, t0, mk):
    prices, days, index = mk
    if not t0 or t0 not in index:
        return None, None
    try:
        return analyze.market_car(symbol, t0, prices, days, index, minimum_pairs=MIN_PAIRS)
    except ValueError:
        return None, None


def attach_car(rows, main_only):
    main_ev = {r["source_slug"]: r for r in analyze.load_analyzed_events()[0]}
    audit = {r["source_slug"]: r for r in v3.read(ROOT / "analysis" / "v3" / "output" / "events_v3.csv")}
    mk = None if main_only else market()
    for r in rows:
        if r["period"] == "main":
            e = main_ev[r["source_slug"]]
            assert e["t0"] == r["t0"]
            r["estimation_n"], r["car_pp"] = e["estimation_n"], e["car_m1_p1_pp"]
            r["car_next_pp"] = e["car_next_session_pp"]
            r["car_confirm_pp"] = num(audit[r["source_slug"]]["car_auditdate_pp"])
        elif main_only:
            r["estimation_n"] = r["car_pp"] = r["car_next_pp"] = r["car_confirm_pp"] = None
        else:
            r["estimation_n"], r["car_pp"] = (try_car(r["symbol"], r["t0"], mk) if r["price_coverage"] == "ok"
                                              else (None, None))
            i = mk[2].get(r["t0"])
            nxt = mk[1][i + 1] if i is not None and i + 1 < len(mk[1]) else ""
            r["car_next_pp"] = try_car(r["symbol"], nxt, mk)[1] if r["car_pp"] is not None else None
            if r["car_pp"] is None:
                r["car_confirm_pp"] = None
            elif r["confirm_t0"] and r["confirm_t0"] != r["t0"]:
                r["car_confirm_pp"] = try_car(r["symbol"], r["confirm_t0"], mk)[1]
            else:
                r["car_confirm_pp"] = r["car_pp"]
    return [r for r in rows if r["car_pp"] is not None]


# ---------------------------------------------------------------- 統計

def design(rows, treat, controls=False, year_fe=True):
    cols, names = [[treat(r) for r in rows]], ["treat"]
    if controls:
        cols += [[r["ln_market_cap"] for r in rows], [r["pb"] for r in rows]]
        names += ["ln_market_cap", "pb"]
    if year_fe:
        years = sorted({r["year"] for r in rows})
        for y in years[1:]:
            cols.append([int(r["year"] == y) for r in rows])
            names.append(f"year_{y}")
    X = np.column_stack([np.ones(len(rows))] + [np.asarray(c, float) for c in cols])
    return X, ["intercept"] + names


def ols(y, X, names, weights=None, clusters=None):
    y = np.asarray(y, float)
    n, k = X.shape
    if n <= k or np.linalg.matrix_rank(X) < k:
        return {"n": n, "error": "too few observations or singular design"}
    w = np.ones(n) if weights is None else np.asarray(weights, float)
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    resid = yw - Xw @ beta
    bread = np.linalg.inv(Xw.T @ Xw)
    if clusters is None:
        meat = (Xw.T * resid ** 2) @ Xw
        cov, dof, kind = bread @ meat @ bread * n / (n - k), n - k, "HC1"
    else:
        ids = sorted(set(clusters))
        g = len(ids)
        meat = np.zeros((k, k))
        for c in ids:
            m = np.array([x == c for x in clusters])
            s = Xw[m].T @ resid[m]
            meat += np.outer(s, s)
        cov = bread @ meat @ bread * (g / (g - 1)) * ((n - 1) / (n - k))
        dof, kind = g - 1, f"CR1 (G={g})"
    se = np.sqrt(np.diag(cov))
    q = stats.t.ppf(0.975, dof)
    j = names.index("treat")
    out = {"n": int(n), "se_type": kind, "treat_coef_pp": float(beta[j]), "treat_se": float(se[j]),
           "treat_ci95_pp": [float(beta[j] - q * se[j]), float(beta[j] + q * se[j])],
           "treat_p_two_sided": float(2 * stats.t.sf(abs(beta[j] / se[j]), dof))}
    if "ln_market_cap" in names:
        out["controls"] = {nm: {"coef_pp": float(beta[i]), "se": float(se[i])} for i, nm in enumerate(names)
                           if nm in ("ln_market_cap", "pb")}
    return out


def compare(rows, in_a, in_b, key, day_index, weights_fn=None):
    a = [r for r in rows if in_a(r) and r.get(key) is not None]
    b = [r for r in rows if in_b(r) and r.get(key) is not None]
    sub = a + b
    treat = lambda r: int(in_a(r))  # noqa: E731
    out = v3.welch([r[key] for r in a], [r[key] for r in b])
    if len(a) < 2 or len(b) < 2:
        return out
    y = [r[key] for r in sub]
    X, nm = design(sub, treat, year_fe=False)
    groups = v3.cluster_ids(sub, day_index)
    out["cluster"] = ols(y, X, nm, clusters=groups)
    X, nm = design(sub, treat, year_fe=True)
    out["year_fe_hc1"] = ols(y, X, nm)
    full = [r for r in sub if r["ln_market_cap"] is not None and r["pb"] is not None]
    X, nm = design(full, treat, controls=True, year_fe=True)
    out["controls_year_fe_hc1"] = ols([r[key] for r in full], X, nm)
    if weights_fn:
        X, nm = design(sub, treat, year_fe=False)
        out["a3_weighted_hc1"] = ols(y, X, nm, weights=weights_fn(sub, in_a))
    return out


def a3_weights(sub, in_a):
    """每年 Exploitive 權重 = 該年營運影響筆數 ÷ 該年 Exploitive 筆數；營運影響權重 1。"""
    na = Counter(r["year"] for r in sub if in_a(r))
    nb = Counter(r["year"] for r in sub if not in_a(r))
    return [1.0 if in_a(r) else na[r["year"]] / nb[r["year"]] for r in sub]


def brief(c):
    keys = ("n_a", "n_b", "mean_a_pp", "mean_b_pp", "difference_pp", "welch_ci95_pp", "welch_p_two_sided",
            "rank_sum_p_two_sided")
    out = {k: c.get(k) for k in keys}
    for m in ("cluster", "year_fe_hc1", "controls_year_fe_hc1", "a3_weighted_hc1"):
        if m in c and "treat_coef_pp" in c[m]:
            out[m] = {k: c[m][k] for k in ("n", "se_type", "treat_coef_pp", "treat_ci95_pp", "treat_p_two_sided")}
    return out


# ---------------------------------------------------------------- 組別

def op(r):
    return r["opimpact"] == 1


def exp(r):
    return r["event_type"] == "Exploitive"


def clean(r):
    return r["earnings_202_auto"] in ("0", "")


def core(field):
    return lambda r: op(r) and r["entity_level"] == "issuer" and r[field] == "Y"


RQ = {
    "RQ2a": (lambda r: op(r) and clean(r), lambda r: exp(r) and clean(r)),
    "RQ2b": (lambda r: core("core_halt")(r) and clean(r), lambda r: exp(r) and clean(r)),
    "RQ2c": (op, exp),
    "RQ2b_S": (lambda r: core("core_halt_src")(r) and clean(r), lambda r: exp(r) and clean(r)),
}


def drop_top(rows, k, key="car_pp"):
    return sorted(rows, key=lambda r: -abs(r[key]))[k:]


def robustness(rows, name, day_index):
    in_a, in_b = RQ[name]
    sub = [r for r in rows if in_a(r) or in_b(r)]
    specs = {
        "drop_top1_abs_car": (drop_top(sub, 1), "car_pp"),
        "drop_top2_abs_car": (drop_top(sub, 2), "car_pp"),
        "drop_top3_abs_car": (drop_top(sub, 3), "car_pp"),
        "next_session": (sub, "car_next_pp"),
        "confirm_date": (sub, "car_confirm_pp"),
        "exclude_any_tagged_8k": ([r for r in sub if r["any_tagged_8k_auto"] in ("0", "")], "car_pp"),
    }
    out = {k: brief(compare(s, in_a, in_b, key, day_index)) for k, (s, key) in specs.items()}
    out["a3_weighted"] = brief(compare(sub, in_a, in_b, "car_pp", day_index, weights_fn=a3_weights))
    if name == "RQ2a":
        for t in ("Disruptive", "Mixed"):
            out[f"{t}_vs_exploitive"] = brief(compare(
                sub, lambda r, t=t: r["event_type"] == t and clean(r), in_b, "car_pp", day_index))
    return out


# ---------------------------------------------------------------- 主程式

def validate_main(rows, day_index):
    """main 期間重現 v3 summary_v3.json（RQ2c 對應 v3 RQ2a；RQ2b 未排除者對應 v3 issuer_core_halt_vs_exploitive）。"""
    s3 = json.loads((ROOT / "analysis" / "v3" / "output" / "summary_v3.json").read_text(encoding="utf-8"))
    m = [r for r in rows if r["period"] == "main"]
    checks = []
    c = compare(m, op, exp, "car_pp", day_index)
    checks.append(("v3 RQ2a 營運影響 − Exploitive", s3["RQ2a_opimpact_vs_exploitive"], c))
    c = compare(m, core("core_halt"), exp, "car_pp", day_index)
    checks.append(("v3 發行人核心停擺 − Exploitive", s3["severity_exploratory"]["issuer_core_halt_vs_exploitive"], c))
    out = []
    for label, ref, got in checks:
        ok = (ref["n_a"] == got["n_a"] and ref["n_b"] == got["n_b"]
              and abs(ref["difference_pp"] - got["difference_pp"]) < 1e-9
              and all(abs(x - y) < 1e-9 for x, y in zip(ref["welch_ci95_pp"], got["welch_ci95_pp"], strict=True)))
        out.append({"check": label, "ok": ok, "v3": [ref["n_a"], ref["n_b"], ref["difference_pp"], ref["welch_ci95_pp"]],
                    "v4": [got["n_a"], got["n_b"], got["difference_pp"], got["welch_ci95_pp"]]})
    h1 = v3.mean_summary(m, day_index)
    out.append({"check": "main 平均 CAR（H1）", "ok": abs(h1["mean_pp"] - s3["H1"]["mean_pp"]) < 1e-9 and h1["n"] == s3["H1"]["n"],
                "v3": [s3["H1"]["n"], s3["H1"]["mean_pp"]], "v4": [h1["n"], h1["mean_pp"]]})
    return out


def run(main_only=False):
    rows = load_merged()
    analyzable = attach_car(rows, main_only)
    days = sorted({r["date"] for r in v3.read(ROOT / "data" / "prices.csv") if r["symbol"] == "SPY"}
                  | ({r["date"] for r in v3.read(V4 / "prices" / "prices_v4.csv") if r["symbol"] == "SPY"}
                     if not main_only else set()))
    day_index = {d: i for i, d in enumerate(days)}
    checks = validate_main(analyzable, day_index)
    if main_only:
        return {"main_validation": checks}
    if not all(c["ok"] for c in checks):
        raise ValueError(f"main 期間未能重現 v3：{checks}")
    samples = {"new": [r for r in analyzable if r["period"] == "new"],
               "main": [r for r in analyzable if r["period"] == "main"], "pooled": analyzable}
    results = {s: {q: compare(rs, *RQ[q], "car_pp", day_index) for q in RQ} for s, rs in samples.items()}
    p_a = results["pooled"]["RQ2a"]["year_fe_hc1"]["treat_p_two_sided"]
    p_b = results["new"]["RQ2b"]["welch_p_two_sided"]
    adj = v3.holm([p_a, p_b])
    pa_fe = results["pooled"]["RQ2a"]["year_fe_hc1"]
    na = results["new"]["RQ2a"]
    nb = results["new"]["RQ2b"]
    verdict = {
        "RQ2a": {"pooled_year_fe_ci_excludes_0": not (pa_fe["treat_ci95_pp"][0] <= 0 <= pa_fe["treat_ci95_pp"][1]),
                 "new_same_sign": math.copysign(1, na["difference_pp"]) == math.copysign(1, pa_fe["treat_coef_pp"]),
                 "holm_p": adj[0]},
        "RQ2b": {"new_welch_ci_excludes_0": not (nb["welch_ci95_pp"][0] <= 0 <= nb["welch_ci95_pp"][1]),
                 "holm_p": adj[1]},
    }
    verdict["RQ2a"]["supported"] = (verdict["RQ2a"]["pooled_year_fe_ci_excludes_0"] and verdict["RQ2a"]["new_same_sign"]
                                    and adj[0] < 0.05)
    verdict["RQ2b"]["supported"] = verdict["RQ2b"]["new_welch_ci_excludes_0"] and adj[1] < 0.05
    new_rows = [r for r in rows if r["period"] == "new"]
    new_op = [r for r in samples["new"] if op(r)]
    summary = {
        "inputs": {"merged_sha256": MERGED_SHA,
                   "prices_v4_sha256": hashlib.sha256((V4 / "prices" / "prices_v4.csv").read_bytes()).hexdigest(),
                   "main_events_sha256": hashlib.sha256((ROOT / "data/raw/events.csv").read_bytes()).hexdigest(),
                   "method": "analyze.market_car: SPY market model, est. window −250…−31, CAR[−1,+1] pp; new period ≥120 pairs"},
        "main_validation": checks,
        "sample": {
            "merged": dict(Counter(r["period"] for r in rows)),
            "analyzable": dict(Counter(r["period"] for r in analyzable)),
            "new_not_analyzable": [{"symbol": r["symbol"], "t0": r["t0"], "price_coverage": r["price_coverage"],
                                    "event_type": r["event_type"]} for r in new_rows if r["car_pp"] is None],
            "event_type": {s: dict(Counter(r["event_type"] for r in rs)) for s, rs in samples.items()},
            "car_next_missing_new": sum(r["car_next_pp"] is None for r in samples["new"]),
            "car_confirm_missing_new": sum(r["car_confirm_pp"] is None for r in samples["new"]),
            "confirm_recomputed_new": sum(bool(r["confirm_t0"]) and r["confirm_t0"] != r["t0"] for r in samples["new"]),
        },
        "H1_mean_car": {s: v3.mean_summary(rs, day_index) for s, rs in samples.items()},
        "groups": {s: {g: v3.mean_summary([r for r in rs if f(r)], day_index)
                       for g, f in (("opimpact", op), ("exploitive", exp), ("issuer_core_halt_Y", core("core_halt")))}
                   for s, rs in samples.items()},
        "results": results,
        "holm": {"RQ2a_pooled_year_fe_p": p_a, "RQ2b_new_welch_p": p_b, "adjusted": {"RQ2a": adj[0], "RQ2b": adj[1]}},
        "verdict": verdict,
        "robustness": {s: {q: robustness(samples[s], q, day_index) for q in ("RQ2a", "RQ2b")} for s in ("new", "pooled")},
        "exploratory_new": {
            "core_halt_Y_vs_NU_within_opimpact": v3.short(v3.welch(
                [r["car_pp"] for r in new_op if r["core_halt"] == "Y"],
                [r["car_pp"] for r in new_op if r["core_halt"] in ("N", "U")])),
            "downtime": {d: v3.mean_summary([r for r in new_op if r["downtime"] == d], day_index)
                         for d in ("le1d", "2to7d", "gt7d", "unknown")},
        },
    }
    OUT.mkdir(exist_ok=True)
    cols = ["period", "year", "source_slug", "symbol", "event_type", "opimpact", "t0", "confirm_t0", "relation",
            "entity_level", "core_halt", "core_halt_src", "downtime", "earnings_202_auto", "any_tagged_8k_auto",
            "ln_market_cap", "pb", "estimation_n", "car_pp", "car_next_pp", "car_confirm_pp", "price_coverage"]
    with (OUT / "events_car_v4.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    (OUT / "summary_v4.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    s = run(main_only="--main-only" in sys.argv)
    print(json.dumps(s["main_validation"], ensure_ascii=False, indent=1))
    if "results" in s:
        for smp in ("new", "main", "pooled"):
            for q in ("RQ2a", "RQ2b", "RQ2c", "RQ2b_S"):
                c = s["results"][smp][q]
                print(smp, q, c.get("n_a"), c.get("n_b"), c.get("difference_pp"), c.get("welch_ci95_pp"),
                      c.get("year_fe_hc1", {}).get("treat_coef_pp"), c.get("year_fe_hc1", {}).get("treat_ci95_pp"))
        print(json.dumps({"holm": s["holm"], "verdict": s["verdict"]}, ensure_ascii=False, indent=1))
