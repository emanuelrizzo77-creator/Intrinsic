"""Pure helpers of the cost-of-equity confirmation (validation/bank_ke_confirmation.py)."""
import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from validation import bank_ke_confirmation as kc  # noqa: E402


def monthly(values, start=date(2015, 1, 15)):
    """Daily-ish series with one observation per month (mid-month) carrying `values`."""
    out, d = [], start
    for v in values:
        out.append((d, v))
        d = (d.replace(day=1) + timedelta(days=32)).replace(day=15)
    return out


class RegressionBeta(unittest.TestCase):
    def test_stock_that_moves_twice_the_market(self):
        mkt, stk, m, s = [100.0], [100.0], 100.0, 100.0
        for i in range(70):
            r = 0.02 if i % 3 else -0.03
            m *= 1 + r
            s *= 1 + 2 * r
            mkt.append(m)
            stk.append(s)
        b = kc.regression_beta(monthly(stk), monthly(mkt), date(2030, 1, 1))
        self.assertAlmostEqual(b, 0.67 * 2 + 0.33, places=6)

    def test_needs_36_months_and_ignores_later_prices(self):
        short = monthly([100.0 + i for i in range(20)])
        self.assertIsNone(kc.regression_beta(short, short, date(2030, 1, 1)))
        series = monthly([100.0 * 1.01 ** i for i in range(80)])
        cut = series[50][0]
        self.assertEqual([x for x in kc.month_ends(series, cut)][-1][2], series[49][1])


class Decision(unittest.TestCase):
    def test_first_candidate_passing_both_rules_ships(self):
        s = {'signals': {'C1_beta1_compete': {'minus_app_3y': {'ci95': [-0.08, 0.1]}, 'share_above_price': 0.4},
                         'C2_beta1_persist': {'minus_app_3y': {'ci95': [-0.03, 0.1]}, 'share_above_price': 0.5},
                         'C3_regression_compete': {'minus_app_3y': {'ci95': [0.0, 0.2]}, 'share_above_price': 0.5}}}
        self.assertEqual(kc.decide(s), 'C2_beta1_persist')
        self.assertFalse(s['signals']['C1_beta1_compete']['R1'])

    def test_level_guard_and_no_winner(self):
        s = {'signals': {c: {'minus_app_3y': {'ci95': [0.0, 0.1]}, 'share_above_price': 0.9} for c in kc.CANDIDATES}}
        self.assertIsNone(kc.decide(s))


if __name__ == '__main__':
    unittest.main()
