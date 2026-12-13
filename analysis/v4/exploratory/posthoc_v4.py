"""T8.1（事後探索）：等價性檢定（TOST）與更長事件窗。定義見 docs/tasks_v4.md T8.1。

    python analysis/v4/exploratory/posthoc_v4.py → output/posthoc_v4.json、output/posthoc_v4.md

看過 T6.2 主要結果後才提出，不改變任何確認性結論；不覆寫 T6.2 的輸出。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

V4 = Path(__file__).resolve().parents[1]
ROOT = V4.parents[1]
sys.path.insert(0, str(V4))
import analyze_v4 as a  # noqa: E402

OUT = V4 / "output"
WINDOWS = ((-1, 1), (0, 5), (0, 10), (0, 20))
BOUNDS = (0.5, 1.0, 1.5)
SAMPLES = (("new", "新期間"), ("main", "main"), ("pooled", "合併"))
RQS = (("RQ2a", "RQ2a 營運影響 − Exploitive（排除財報重疊）"), ("RQ2b", "RQ2b 發行人核心停擺 − Exploitive（排除財報重疊）"),
       ("RQ2c", "RQ2c 營運影響 − Exploitive（不排除）"))


def window_car(symbol, t0, prices, days, index, lo, hi, minimum):
    """與 analyze.market_car 相同的市場模型，只把 CAR 窗改為 [lo, hi]。"""
    i = index[t0]
    pairs = {}
    for pos in range(max(1, i - 250), min(len(days), i + hi + 1)):
        prev, cur = days[pos - 1], days[pos]
        if all((s, d) in prices for s in (symbol, "SPY") for d in (prev, cur)):
            pairs[pos - i] = tuple(prices[s, cur] / prices[s, prev] - 1 for s in (symbol, "SPY"))
    sample = np.array([pr for off, pr in pairs.items() if off <= -31])
    if len(sample) < minimum or any(off not in pairs for off in range(lo, hi + 1)):
        return None
    X = np.column_stack((np.ones(len(sample)), sample[:, 1]))
    (alpha, beta), *_ = np.linalg.lstsq(X, sample[:, 0], rcond=None)
    return sum(100 * (pairs[o][0] - alpha - beta * pairs[o][1]) for o in range(lo, hi + 1))


def markets():
    def load(path, keep=lambda r: True):
        prices = {(r["symbol"], r["date"]): float(r["adjusted_close"]) for r in a.v3.read(path) if keep(r)}
        days = sorted(d for s, d in prices if s == "SPY")
        return prices, days, {d: i for i, d in enumerate(days)}
    return {"main": load(ROOT / "data" / "prices.csv"), "new": load(V4 / "prices" / "prices_v4.csv"),
            "main_ext": load(V4 / "prices" / "prices_main_ext.csv", lambda r: r["status"] == "validated")}


def tost(x, y, bound):
    x, y = np.asarray(x, float), np.asarray(y, float)
    va, vb = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y)
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(x) - 1) + vb ** 2 / (len(y) - 1))
    d = x.mean() - y.mean()
    p_low = stats.t.sf((d + bound) / se, df)   # H0: d <= −bound
    p_high = stats.t.cdf((d - bound) / se, df)  # H0: d >= +bound
    q90, q95 = stats.t.ppf(0.95, df), stats.t.ppf(0.975, df)
    p_tost = float(max(p_low, p_high))
    return {"bound": bound, "diff": float(d), "se": se, "df": float(df), "p_tost": p_tost,
            "ci90": [float(d - q90 * se), float(d + q90 * se)], "ci95": [float(d - q95 * se), float(d + q95 * se)],
            "equivalent": bool(p_tost < 0.05)}


def run():
    rows = a.attach_car(a.load_merged(), main_only=False)
    mk = markets()
    ext_syms = {s for s, _ in mk["main_ext"][0]}
    ext_check, ext_fallback = [], []
    for r in rows:
        prices, days, index = mk[r["period"]]
        m = (a.analyze.CAR_SAMPLE_ESTIMATION_MINIMUMS[r["status_main"]] if r["period"] == "main" else a.MIN_PAIRS)
        for lo, hi in WINDOWS:
            r[f"car_{lo}_{hi}"] = window_car(r["symbol"], r["t0"], prices, days, index, lo, hi, m)
        r["long_window_source"] = r["period"]
        if r["period"] == "main":
            # 長窗口改用延伸行情；須先通過：延伸行情算的 CAR[−1,+1] 與 main CAR 相差 < 0.01 pp
            ok = False
            if r["symbol"] in ext_syms:
                pe, de, ie = mk["main_ext"]
                c = window_car(r["symbol"], r["t0"], pe, de, ie, -1, 1, m)
                ok = c is not None and abs(c - r["car_pp"]) < 0.01
                ext_check.append(abs(c - r["car_pp"]) if c is not None else None)
            if ok:
                for lo, hi in WINDOWS[1:]:
                    r[f"car_{lo}_{hi}"] = window_car(r["symbol"], r["t0"], pe, de, ie, lo, hi, m)
                r["long_window_source"] = "main_ext"
            else:
                ext_fallback.append(r["symbol"])
    # 驗證：[−1,+1] 與正式 CAR 相同
    worst = max(abs(r["car_-1_1"] - r["car_pp"]) for r in rows)
    if worst > 1e-9:
        raise ValueError(f"window_car 無法重現 car_pp：{worst}")
    all_days = sorted(set(mk["main"][1]) | set(mk["new"][1]))
    day_index = {d: i for i, d in enumerate(all_days)}
    samples = {"new": [r for r in rows if r["period"] == "new"], "main": [r for r in rows if r["period"] == "main"],
               "pooled": rows}

    out = {"validation_window_m1_p1_max_abs_diff": worst,
           "main_ext": {"used": sum(r["long_window_source"] == "main_ext" for r in rows),
                        "fallback_to_main_prices": sorted(ext_fallback),
                        "max_abs_diff_car_m1_p1": max(x for x in ext_check if x is not None)},
           "equivalence": {}, "windows": {}}
    for k, _ in SAMPLES:
        out["equivalence"][k] = {}
        for q, _ in RQS:
            in_a, in_b = a.RQ[q]
            x = [r["car_pp"] for r in samples[k] if in_a(r)]
            y = [r["car_pp"] for r in samples[k] if in_b(r)]
            res = [tost(x, y, b) for b in BOUNDS]
            ref = a.v3.welch(x, y)["welch_ci95_pp"]  # 與 v3 Welch CI 交叉檢查
            assert all(abs(u - v) < 1e-9 for u, v in zip(res[0]["ci95"], ref, strict=True))
            for t in res:  # TOST 等價 ⇔ 90% CI 落在界限內
                assert t["equivalent"] == (-t["bound"] < t["ci90"][0] and t["ci90"][1] < t["bound"])
            out["equivalence"][k][q] = {"n_a": len(x), "n_b": len(y), "tests": res,
                                        "min_equivalence_bound": max(abs(res[0]["ci90"][0]), abs(res[0]["ci90"][1]))}
    for lo, hi in WINDOWS:
        key = f"car_{lo}_{hi}"
        w = out["windows"][f"[{lo:+d},{hi:+d}]"] = {}
        for k, _ in SAMPLES:
            sub = [r for r in samples[k] if r[key] is not None]
            h = a.v3.mean_summary(sub, day_index, key=key)
            w[k] = {"n_missing": len(samples[k]) - len(sub), "H1": h, "contrasts": {}}
            for q, _ in RQS:
                in_a, in_b = a.RQ[q]
                w[k]["contrasts"][q] = a.v3.welch([r[key] for r in sub if in_a(r)], [r[key] for r in sub if in_b(r)])
    (OUT / "posthoc_v4.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    write_md(out)
    return out


def f(x):
    return "—" if x is None else f"{x:+.2f}"


def ci(v):
    return "—" if not v else f"[{v[0]:+.2f}, {v[1]:+.2f}]"


def write_md(o):
    L = ["# T8.1 事後探索：等價性檢定與更長事件窗（由 posthoc_v4.py 產生）", "",
         "> **事後探索（post hoc）：** 看過 T6.2 主要結果後才提出，不改變任何確認性結論。等價界限也是看過結果後才選定。", "",
         f"驗證：自寫窗口函式在 CAR[−1,+1] 與正式 CAR 的最大差 {o['validation_window_m1_p1_max_abs_diff']:.1e}。", "",
         f"main 長窗口：{o['main_ext']['used']} 筆改用延伸行情（prices/prices_main_ext.csv；用它算的 CAR[−1,+1] 與 main 最大差 "
         f"{o['main_ext']['max_abs_diff_car_m1_p1']:.1e} pp）；沿用 main 行情者：{'、'.join(o['main_ext']['fallback_to_main_prices']) or '無'}"
         "（main 行情非 Yahoo 來源，長窗口可能缺值）。", "",
         "## 1. 等價性檢定（TOST，Welch）", "",
         "等價 = 兩個單尾檢定都在 5% 拒絕，等同 90% CI 完全落在 ±界限內。「最小等價界限」是能宣稱等價的最小 ±界限。", "",
         "| 比較 | 樣本 | n | 差距 | 90% CI | ±0.5 | ±1.0 | ±1.5 | 最小等價界限 |", "|---|---|---|---|---|---|---|---|---|"]
    for q, ql in RQS:
        for k, kl in SAMPLES:
            e = o["equivalence"][k][q]
            t = e["tests"]
            cells = " | ".join(("等價" if x["equivalent"] else "否") + f"（p={x['p_tost']:.3f}）" for x in t)
            L.append(f"| {ql} | {kl} | {e['n_a']} 對 {e['n_b']} | {f(t[0]['diff'])} | {ci(t[0]['ci90'])} | {cells} | "
                     f"±{e['min_equivalence_bound']:.2f} |")
    L += ["", "## 2. 更長事件窗", "", "### 平均 CAR（全部事件）", "",
          "| 窗口 | 樣本 | n | 缺值 | 平均 | 95% CI | 群聚 95% CI |", "|---|---|---|---|---|---|---|"]
    for wk, w in o["windows"].items():
        for k, kl in SAMPLES:
            h = w[k]["H1"]
            L.append(f"| {wk} | {kl} | {h['n']} | {w[k]['n_missing']} | {f(h['mean_pp'])} | {ci(h['ci95_pp'])} | "
                     f"{ci(h.get('cluster_ci95_pp'))} |")
    for q, ql in RQS:
        L += ["", f"### {ql}", "", "| 窗口 | 樣本 | n 前 | n 後 | 平均 前 | 平均 後 | 差距 | Welch 95% CI | p |",
              "|---|---|---|---|---|---|---|---|---|"]
        for wk, w in o["windows"].items():
            for k, kl in SAMPLES:
                c = w[k]["contrasts"][q]
                pv = c.get("welch_p_two_sided")
                L.append(f"| {wk} | {kl} | {c['n_a']} | {c['n_b']} | {f(c.get('mean_a_pp'))} | {f(c.get('mean_b_pp'))} | "
                         f"{f(c.get('difference_pp'))} | {ci(c.get('welch_ci95_pp'))} | {'—' if pv is None else f'{pv:.3f}'} |")
    (OUT / "posthoc_v4.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    run()
    print((OUT / "posthoc_v4.md").read_text(encoding="utf-8"))
