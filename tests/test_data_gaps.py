"""Data gaps closed for the universal engine: PP&E depreciation fallback, revenue from gross profit, IFRS tags."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intrinsic import forecast as dm  # noqa: E402
from intrinsic.foreign_filers import IFRS_TO_US_GAAP  # noqa: E402
from intrinsic.sec_tags import audit_companyfacts  # noqa: E402


def row(y, ppe, da, dep=None, am=None):
    return {'Fiscal year end': f'{y}-12-31', 'Net PP&E': ppe, 'D&A verified': da, 'Depreciation': dep,
            'Amortization': am}


class PpeDepreciationFallback(unittest.TestCase):
    def test_total_da_above_ppe_switches_to_the_depreciation_tag(self):
        """RELX: total D&A ~1.0B on ~0.1B Net PP&E; the PP&E depreciation tag is ~40M."""
        h = [row(y, 100.0, 1000.0, dep=40.0) for y in range(2020, 2026)]
        d = dm.historical_diagnostics(h)
        self.assertAlmostEqual(d['latest_depreciation'], 40.0)
        self.assertTrue(all(abs(r - 0.4) < 1e-9 for r in d['dep_rates']))
        self.assertIn('PP&E depreciation tag', d['dep_method'][0])

    def test_plausible_total_da_is_kept(self):
        h = [row(y, 100.0, 15.0, dep=10.0) for y in range(2020, 2026)]
        self.assertAlmostEqual(dm.historical_diagnostics(h)['latest_depreciation'], 15.0)

    def test_no_depreciation_tag_keeps_the_original_series(self):
        h = [row(y, 100.0, 1000.0) for y in range(2020, 2026)]
        self.assertGreater(dm.historical_diagnostics(h)['dep_rates'][0], 1)


def fact(*years_vals, start_day='01-01', end_day='12-31'):
    return {'units': {'USD': [{'start': f'{y}-{start_day}', 'end': f'{y}-{end_day}', 'val': v, 'form': '10-K',
                               'filed': f'{y + 1}-02-20'} for y, v in years_vals]}}


class RevenueFromGrossProfit(unittest.TestCase):
    def test_missing_revenue_is_gross_profit_plus_cost_of_revenue(self):
        """Asure Software tags revenue by product only from 2024."""
        p = {'facts': {'us-gaap': {
            'Revenues': fact((2022, 96.0), (2023, 119.0)),
            'OperatingIncomeLoss': fact((2022, -11.0), (2023, -3.0), (2024, -11.0), (2025, -8.0)),
            'GrossProfit': fact((2024, 80.0), (2025, 94.9)),
            'CostOfGoodsAndServicesSold': fact((2024, 39.8), (2025, 45.6))}}}
        rows = {r['Fiscal year end']: r for r in audit_companyfacts(p, last_n=5)['rows']}
        self.assertAlmostEqual(rows['2025-12-31']['Revenue'], 140.5)
        self.assertAlmostEqual(rows['2023-12-31']['Revenue'], 119.0)
        self.assertIn('derived', rows['2025-12-31']['SEC tag provenance']['Revenue'])

    def test_reported_revenue_is_never_overwritten(self):
        p = {'facts': {'us-gaap': {'Revenues': fact((2025, 150.0)), 'GrossProfit': fact((2025, 80.0)),
                                   'CostOfRevenue': fact((2025, 50.0))}}}
        self.assertEqual(audit_companyfacts(p)['rows'][-1]['Revenue'], 150.0)


class IfrsDepreciation(unittest.TestCase):
    def test_cash_flow_depreciation_concepts_are_mapped(self):
        self.assertIn('AdjustmentsForDepreciationAndAmortisationExpense',
                      IFRS_TO_US_GAAP['DepreciationDepletionAndAmortization'])
        self.assertIn('DepreciationExpense', IFRS_TO_US_GAAP['Depreciation'])


if __name__ == '__main__':
    unittest.main()
