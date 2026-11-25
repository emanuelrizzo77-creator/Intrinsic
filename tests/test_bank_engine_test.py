"""Pure helpers of the bank and insurer engine test (validation/bank_engine_test.py)."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intrinsic import bank_model as bm  # noqa: E402
from validation import bank_engine_test as bt  # noqa: E402


def row(cik=1, last=0.12, start=0.10, long=0.08, median=0.09, **real):
    r = {'cik': cik, 'roe_last': last, 'roe_start': start, 'roe_long': long, 'roe_median': median}
    r.update({f'roe_real_{h}y': real.get(f'h{h}') for h in bt.HORIZONS})
    return r


class Forecasts(unittest.TestCase):
    def test_fade_matches_the_engine(self):
        self.assertEqual(bt.FADE, bm.FADE)
        self.assertAlmostEqual(bt.model_roe(0.10, 0.08, 1), 0.08 + 0.02 * 0.75)
        self.assertAlmostEqual(bt.model_roe(0.10, 0.08, 0), 0.10)
        self.assertAlmostEqual(bt.model_roe(0.10, 0.08, 3, fade=0.0), 0.08)

    def test_engine_path_is_what_the_model_forecasts(self):
        hist = [{'Fiscal year end': f'{2010 + i}-12-31', 'ROE': x, 'Book value growth': 0.05, 'Payout ratio': 0.4,
                 'Net income to common': 100.0, 'Common equity': 1000.0} for i, x in enumerate((0.06, 0.08, 0.12, 0.10, 0.14))]
        d = bm.derive_assumptions(hist, 0.09, 0.025, 'base')['drivers']
        self.assertAlmostEqual(d['roe_start']['value'], (0.12 + 0.10 + 0.14) / 3)
        self.assertAlmostEqual(d['roe_long']['value'], 0.10)

    def test_benchmarks(self):
        r = row()
        self.assertEqual(bt.forecast(r, 'random_walk', 3), 0.12)
        self.assertEqual(bt.forecast(r, 'mean_3y', 3), 0.10)
        self.assertEqual(bt.forecast(r, 'hist_median', 3), 0.09)

    def test_errors_are_clipped(self):
        self.assertEqual(bt.clipped_error(0.10, -2.0), 0.5)
        self.assertEqual(bt.clipped_error(0.10, 0.70), -0.5)
        self.assertIsNone(bt.clipped_error(0.10, None))

    def test_mae_and_bias_skip_missing_outcomes(self):
        rows = [row(h1=0.10), row(h1=0.14), row(h1=None)]
        self.assertAlmostEqual(bt.mae(rows, 'random_walk', 1), (0.02 + 0.02) / 2)
        self.assertAlmostEqual(bt.bias(rows, 'random_walk', 1), (0.02 - 0.02) / 2)
        self.assertIsNone(bt.mae([row()], 'model', 1))


class Dates(unittest.TestCase):
    def test_same_fiscal_year_tolerates_52_53_week_years(self):
        ends = [date(2019, 12, 28), date(2021, 1, 2)]
        self.assertEqual(bt.same_fiscal_year(ends, date(2020, 12, 31)), date(2021, 1, 2))
        self.assertIsNone(bt.same_fiscal_year(ends, date(2020, 6, 30)))


if __name__ == '__main__':
    unittest.main()
