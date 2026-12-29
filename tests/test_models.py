import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from valuation.models import dcf_gordon, dcf_exit_multiple, project_fcf, trading_comps_ev, precedent_transactions_ev
from valuation.monte_carlo import run_monte_carlo, summarize_simulation


class ValuationSmokeTests(unittest.TestCase):
    def test_perpetuity_and_exit_multiple(self):
        self.assertAlmostEqual(dcf_gordon([10], 0.10, 0), 100)
        self.assertAlmostEqual(dcf_exit_multiple([10], 20, 5, 0.10), 100)

    def test_median_multiples(self):
        self.assertEqual(trading_comps_ev(20, [4, 6, 100]), 120)
        self.assertEqual(precedent_transactions_ev(20, [3, 8, 100]), 160)

    def test_flat_revenue_fcf(self):
        result = project_fcf(100, [0, 0], .2, .25, .04, .05, .1)
        np.testing.assert_allclose(result, [11, 11])

    def test_simulation_repeats_and_is_finite(self):
        first = run_monte_carlo(n_sims=32, seed=123)
        second = run_monte_carlo(n_sims=32, seed=123)
        pd.testing.assert_frame_equal(first, second)
        self.assertTrue((first.wacc > first.terminal_growth).all())
        self.assertTrue(np.isfinite(first.implied_price).all())
        summary = summarize_simulation(first)
        self.assertLessEqual(summary["p10"], summary["p50"])
        self.assertLessEqual(summary["p50"], summary["p90"])


if __name__ == "__main__":
    unittest.main()
