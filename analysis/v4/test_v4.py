"""T6.3a–b：analyze_v4.py 與 merge_v4.py 的測試。

    python -m unittest discover -s analysis/v4 -p "test_v4.py"

RealData 類別會讀取已凍結的輸入並重跑 merge_v4、analyze_v4（需要本機快取；SEC 與 Yahoo 資料都已快取）。
"""
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

V4 = Path(__file__).resolve().parent
sys.path.insert(0, str(V4))
import analyze_v4 as a  # noqa: E402
import merge_v4 as m  # noqa: E402


def row(etype="Exploitive", car=0.0, year="2023", t0=None, entity="issuer", core="", src="", e202="0", tagged="0",
        cap=20.0, pb=2.0, issuer="1"):
    return {"event_type": etype, "opimpact": {"Disruptive": 1, "Mixed": 1, "Exploitive": 0}.get(etype),
            "car_pp": car, "year": year, "t0": t0 or f"{year}-03-01", "entity_level": entity, "core_halt": core,
            "core_halt_src": src, "earnings_202_auto": e202, "any_tagged_8k_auto": tagged, "ln_market_cap": cap,
            "pb": pb, "issuer_id": issuer}


class OlsTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        self.n = 60
        self.treat = rng.integers(0, 2, self.n)
        self.x = rng.normal(size=self.n)
        self.y = 1.5 * self.treat + 0.7 * self.x + rng.normal(size=self.n)
        self.X = np.column_stack([np.ones(self.n), self.treat, self.x])
        self.names = ["intercept", "treat", "x"]

    def test_hc1_matches_v3(self):
        mine = a.ols(self.y, self.X, self.names)
        ref = a.v3.ols_hc1(self.y, [self.treat, self.x], ["treat", "x"])["coefficients"]["treat"]
        self.assertAlmostEqual(mine["treat_coef_pp"], ref["coef_pp"], places=10)
        self.assertAlmostEqual(mine["treat_se"], ref["se"], places=10)

    def test_cr1_singletons_equal_hc1(self):
        h = a.ols(self.y, self.X, self.names)
        c = a.ols(self.y, self.X, self.names, clusters=list(range(self.n)))
        self.assertAlmostEqual(h["treat_se"], c["treat_se"], places=10)

    def test_unit_weights_equal_unweighted(self):
        h = a.ols(self.y, self.X, self.names)
        w = a.ols(self.y, self.X, self.names, weights=np.ones(self.n))
        self.assertAlmostEqual(h["treat_coef_pp"], w["treat_coef_pp"], places=10)

    def test_integer_weights_equal_duplicated_rows_coefficient(self):
        w = np.array([2 if i % 3 == 0 else 1 for i in range(self.n)])
        rep = np.repeat(np.arange(self.n), w)
        dup = a.ols(self.y[rep], self.X[rep], self.names)
        wt = a.ols(self.y, self.X, self.names, weights=w)
        self.assertAlmostEqual(dup["treat_coef_pp"], wt["treat_coef_pp"], places=10)

    def test_recovers_slope(self):
        y = 3.0 * self.treat + 2.0
        self.assertAlmostEqual(a.ols(y, self.X, self.names)["treat_coef_pp"], 3.0, places=10)

    def test_cluster_se_larger_when_errors_shared(self):
        groups = [i // 10 for i in range(self.n)]
        shock = np.repeat(np.random.default_rng(2).normal(scale=3, size=6), 10)
        y = self.y + shock
        self.assertEqual(a.ols(y, self.X, self.names, clusters=groups)["se_type"], "CR1 (G=6)")


class DesignTests(unittest.TestCase):
    def test_year_fe_baseline_is_earliest(self):
        rows = [row(year=y) for y in ("2024", "2022", "2023", "2022")]
        X, names = a.design(rows, lambda r: 0, year_fe=True)
        self.assertEqual(names, ["intercept", "treat", "year_2023", "year_2024"])
        self.assertEqual(X.shape, (4, 4))

    def test_controls_columns(self):
        _, names = a.design([row(), row()], lambda r: 1, controls=True, year_fe=False)
        self.assertEqual(names, ["intercept", "treat", "ln_market_cap", "pb"])

    def test_a3_weights(self):
        sub = [row("Mixed", year="2022"), row("Mixed", year="2022"), row(year="2022"), row(year="2022"),
               row(year="2022"), row(year="2022"), row("Disruptive", year="2023"), row(year="2023")]
        w = a.a3_weights(sub, a.op)
        self.assertEqual(w[:2], [1.0, 1.0])
        self.assertEqual(w[2:6], [0.5] * 4)
        self.assertEqual(w[7], 1.0)


class GroupTests(unittest.TestCase):
    def test_rq_groups(self):
        op_clean = row("Mixed", core="Y")
        op_earn = row("Disruptive", core="Y", e202="1")
        op_sub = row("Mixed", core="Y", entity="subsidiary")
        op_src = row("Mixed", core="N", src="Y")
        ex_clean, ex_earn = row(), row(e202="1")
        a2, b2 = a.RQ["RQ2a"]
        self.assertEqual([a2(r) for r in (op_clean, op_earn, op_sub, op_src)], [True, False, True, True])
        self.assertEqual([b2(r) for r in (ex_clean, ex_earn, op_clean)], [True, False, False])
        ab, _ = a.RQ["RQ2b"]
        self.assertEqual([ab(r) for r in (op_clean, op_earn, op_sub, op_src)], [True, False, False, False])
        asrc, _ = a.RQ["RQ2b_S"]
        self.assertEqual([asrc(r) for r in (op_clean, op_src)], [False, True])
        ac, bc = a.RQ["RQ2c"]
        self.assertTrue(ac(op_earn) and bc(ex_earn))

    def test_drop_top_removes_largest_absolute(self):
        rows = [row(car=c) for c in (1.0, -9.0, 4.0, -2.0)]
        self.assertEqual([r["car_pp"] for r in a.drop_top(rows, 2)], [-2.0, 1.0])

    def test_merged_hash_enforced(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "merged.csv"
            p.write_text("period\nnew\n", encoding="utf-8")
            with mock.patch.object(a, "MERGED", p), self.assertRaises(ValueError):
                a.load_merged()

    def test_try_car_missing_day(self):
        self.assertEqual(a.try_car("X", "", ({}, [], {})), (None, None))
        self.assertEqual(a.try_car("X", "2023-01-03", ({}, [], {})), (None, None))


class MergeTests(unittest.TestCase):
    days = ["2023-01-03", "2023-01-04", "2023-01-05", "2023-01-06", "2023-01-09"]

    def check(self, filings):
        return m.filings_check("1", "2023-01-05", self.days, {"1": filings})

    def f(self, date, form="8-K", items=""):
        return {"filingDate": date, "form": form, "items": items}

    def test_on_or_next(self):
        self.assertEqual(m.on_or_next(self.days, "2023-01-07"), "2023-01-09")
        self.assertEqual(m.on_or_next(self.days, "2023-01-05"), "2023-01-05")
        self.assertEqual(m.on_or_next(self.days, ""), "")

    def test_window_and_items(self):
        base = [self.f("2022-01-01", "10-K")]
        r = self.check(base + [self.f("2023-01-04", items="2.02,9.01")])
        self.assertEqual((r["earnings_202_auto"], r["any_tagged_8k_auto"], r["filing_check_status"]), (1, 1, "ok"))
        r = self.check(base + [self.f("2023-01-06", items="5.02")])
        self.assertEqual((r["earnings_202_auto"], r["any_tagged_8k_auto"]), (0, 1))
        r = self.check(base + [self.f("2023-01-03", items="2.02"), self.f("2023-01-09", items="2.02")])
        self.assertEqual((r["earnings_202_auto"], r["any_tagged_8k_auto"]), (0, 0))  # 窗外
        r = self.check(base + [self.f("2023-01-05", items="1.05,8.01")])
        self.assertEqual((r["earnings_202_auto"], r["any_tagged_8k_auto"]), (0, 0))  # 非指定 Item

    def test_foreign_and_incomplete(self):
        r = self.check([self.f("2022-01-01", "20-F"), self.f("2023-01-05", "6-K")])
        self.assertEqual(r["filing_check_status"], "foreign_6k_no_items")
        r = self.check([self.f("2023-01-05", items="2.02")])
        self.assertEqual(r["filing_check_status"], "filing_history_incomplete")
        self.assertEqual(m.filings_check("", "2023-01-05", self.days, {})["filing_check_status"], "cik_missing")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads((V4 / "output" / "summary_v4.json").read_text(encoding="utf-8"))
        with (V4 / "output" / "events_car_v4.csv").open(encoding="utf-8-sig") as f:
            cls.events = list(csv.DictReader(f))

    def test_main_validation_recorded(self):
        checks = self.summary["main_validation"]
        self.assertTrue(all(c["ok"] for c in checks))
        h1 = next(c for c in checks if c["check"].startswith("main 平均"))
        self.assertEqual(h1["v4"][0], 192)
        self.assertAlmostEqual(h1["v4"][1], -0.7291, places=4)

    def test_counts_consistent(self):
        with_car = [e for e in self.events if e["car_pp"]]
        self.assertEqual(len(self.events), 477)
        self.assertEqual(len(with_car), self.summary["H1_mean_car"]["pooled"]["n"])
        self.assertEqual(sum(e["period"] == "new" for e in with_car), self.summary["H1_mean_car"]["new"]["n"])
        mean_new = np.mean([float(e["car_pp"]) for e in with_car if e["period"] == "new"])
        self.assertAlmostEqual(mean_new, self.summary["H1_mean_car"]["new"]["mean_pp"], places=10)

    def test_rerun_reproduces_hashes(self):
        before = {p: sha(V4 / p) for p in ("merged_v4.csv", "output/events_car_v4.csv", "output/summary_v4.json")}
        with mock.patch("builtins.print"):
            m.main()
            a.run()
        self.assertEqual(before, {p: sha(V4 / p) for p in before})


if __name__ == "__main__":
    unittest.main()
