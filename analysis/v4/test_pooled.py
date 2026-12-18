import csv
import unittest

import numpy as np
from scipy import stats

from analysis.v4 import pooled_rq as pooled


class PooledTests(unittest.TestCase):
    def test_wald_invariant_to_reference(self):
        rng = np.random.default_rng(17)
        kind = np.arange(120) % 3
        z = rng.normal(size=len(kind))
        y = z + 0.25 * kind + rng.normal(size=len(kind))
        designs = [np.column_stack([np.ones(len(y)), kind == i, kind == j, z])
                   for i, j in [(1, 2), (0, 2)]]
        np.testing.assert_allclose(*[pooled.joint_test(x, y) for x in designs])

    def test_export(self):
        root = pooled.v4.ROOT / "output"
        with (pooled.v4.ROOT / "data/events.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 477)
        self.assertEqual(len({(r["symbol"], r["t0"]) for r in rows}), len(rows))
        for row in rows:
            self.assertEqual(row["year"], row["t0"][:4])
            self.assertEqual(row["in_rq1"] == "1", bool(row["car_pp"]))
            self.assertEqual(row["in_rq2_ols"] == "1", all(row[k] for k in ("car_pp", "pb", "ln_market_cap")))
        report = (root / "report.md").read_text(encoding="utf-8")
        self.assertIn("](../data/events.csv)", report)
        for chart in ("distribution", "by-event-type", "by-8k", "timeline"):
            path = f"charts/car-{chart}.png"
            self.assertIn(f"]({path})", report)
            self.assertTrue((root / path).is_file())
        for field, n in [("in_rq1", 457), ("in_rq2_ols", 405)]:
            y = [float(r["car_pp"]) for r in rows if r[field] == "1"]
            self.assertEqual(len(y), n)
            self.assertIn(f"|{n}|{np.mean(y):.3f}|", report)
            self.assertIn(f"|{stats.ttest_1samp(y, 0).pvalue:.5g}|", report)
