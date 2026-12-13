"""analyze_v3.py 的測試。執行：python -m unittest discover -s analysis/v3 -p "test_*.py" """
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_v3 as v3  # noqa: E402


def event(slug, etype="Exploitive", car=-1.0, symbol="A", cik="1", t0="2025-01-02", status="included_car_sample"):
    return {"source_slug": slug, "symbol": symbol, "cik": cik, "t0": t0, "analysis_status": status,
            "event_type": etype, "confound_status": "no_tagged_8k_found", "ln_market_cap_proxy": "20",
            "pb_proxy": "2", "car_m1_p1_pp": car, "car_next_session_pp": None, "estimation_n": 200}


def audit(slug, ops="Y", t0="2025-01-02", status="exact", symbol="A"):
    return {"source_slug": slug, "operations_first": ops, "t0": t0, "date_status": status, "symbol": symbol}


class BuildTests(unittest.TestCase):
    def test_merge_and_group_definitions(self):
        umd = {s: {"event_subtype": "x"} for s in ("a", "b", "c")}
        rows = v3.build_events([event("a", "Disruptive"), event("b", "Mixed"), event("c")], umd,
                               {"a": audit("a", "Y"), "c": audit("c", "N")})
        by = {r["source_slug"]: r for r in rows}
        self.assertEqual([by[s]["opimpact"] for s in "abc"], [1, 1, 0])
        self.assertEqual([by[s]["operations_first"] for s in "abc"], ["Y", None, "N"])
        self.assertEqual(by["a"]["umd_event_subtype"], "x")

    def test_event_missing_from_umd_is_rejected(self):
        with self.assertRaises(ValueError):
            v3.build_events([event("a")], {}, {})

    def test_bad_operations_code_is_rejected(self):
        with self.assertRaises(ValueError):
            v3.build_events([event("a")], {"a": {}}, {"a": audit("a", "maybe")})

    def test_audit_hash_is_enforced(self):
        with self.assertRaises(ValueError):
            v3.load_audit(expected_sha="0" * 64)


class StatTests(unittest.TestCase):
    def test_holm(self):
        self.assertEqual([round(x, 6) for x in v3.holm([0.01, 0.04, 0.03])], [0.03, 0.06, 0.06])

    def test_welch_difference_and_direction(self):
        w = v3.welch([-5, -4, -6, -5], [0, 1, -1, 0])
        self.assertAlmostEqual(w["difference_pp"], -5.0)
        self.assertLess(w["welch_ci95_pp"][1], 0)

    def test_ols_recovers_slope(self):
        x = [0, 1, 0, 1, 0, 1, 0, 1]
        y = [1 + 2 * v + e for v, e in zip(x, [0.1, -0.1, 0.05, -0.05, 0.0, 0.02, -0.02, 0.0])]
        slope, _ = np.polyfit(x, y, 1)
        self.assertAlmostEqual(v3.ols_hc1(y, [x], ["x"])["coefficients"]["x"]["coef_pp"], slope, places=10)

    def test_cluster_joins_same_issuer_and_overlapping_windows(self):
        index = {"d0": 0, "d1": 1, "d9": 9, "d20": 20}
        rows = [{"issuer_id": "1", "t0": "d0"}, {"issuer_id": "2", "t0": "d1"},
                {"issuer_id": "1", "t0": "d20"}, {"issuer_id": "3", "t0": "d9"}]
        g = v3.cluster_ids(rows, index)
        self.assertEqual(len({g[0], g[1], g[2]}), 1)
        self.assertNotEqual(g[3], g[0])

    def test_drop_extremes_removes_largest_absolute(self):
        rows = [{"car_pp": x} for x in (1.0, -9.0, 3.0, None)]
        self.assertEqual([r["car_pp"] for r in v3.drop_extremes(rows, 1)], [3.0, 1.0])


class FreezeTests(unittest.TestCase):
    def test_severity_hash_is_enforced(self):
        with self.assertRaises(ValueError):
            v3.attach_severity([], expected_sha="0" * 64)

    def test_severity_must_cover_exactly_opimpact_events(self):
        rows = [{"source_slug": "zz", "opimpact": 1, "umd_industry": "Manufacturing"}]
        with self.assertRaises(ValueError):
            v3.attach_severity(rows)


class RealDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.rows, cls.summary = v3.run(Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_reproduces_main_report_mean(self):
        self.assertEqual(self.summary["H1"]["n"], 192)
        self.assertAlmostEqual(self.summary["H1"]["mean_pp"], -0.7291, places=4)

    def test_group_counts_match_main(self):
        self.assertEqual(self.summary["sample"]["event_type"], {"Exploitive": 166, "Disruptive": 13, "Mixed": 13})
        ops = self.summary["sample"]["operations_first"]
        self.assertEqual(ops["Y"] + ops["N"] + ops["U"], 111)

    def test_severity_and_industry_attached(self):
        op = [r for r in self.rows if r["opimpact"] == 1]
        self.assertEqual(len(op), 26)
        self.assertTrue(all(r["core_halt"] in {"Y", "N", "U"} for r in op))
        self.assertTrue(all(r["core_halt"] is None for r in self.rows if r["opimpact"] == 0))
        self.assertTrue(all(r["dependent_industry"] in (0, 1) for r in self.rows))

    def test_earnings_check_counts(self):
        e = self.summary["earnings_overlap_check"]
        self.assertEqual((e["opimpact_recorded_8k_n"], e["opimpact_item_202_n"]), (7, 5))
        c = e["opimpact_excl_item202_vs_exploitive_excl_recorded8k"]
        self.assertEqual((c["n_a"], c["n_b"]), (21, 148))

    def test_audit_date_car_equals_main_when_unchanged(self):
        for r in self.rows:
            if r["audit_t0"] in (None, r["t0"]) or r["audit_date_status"] not in v3.STRICT_DATES:
                self.assertEqual(r["car_auditdate_pp"], r["car_pp"])


if __name__ == "__main__":
    unittest.main()
