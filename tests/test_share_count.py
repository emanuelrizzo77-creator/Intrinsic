"""Share count kept current (intrinsic/share_count.py)."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intrinsic import share_count as sc  # noqa: E402


def payload(*covers):
    """covers: (end, val, form, filed, accn)."""
    return {'facts': {'dei': {'EntityCommonStockSharesOutstanding': {'units': {'shares': [
        {'end': e, 'val': v, 'form': f, 'filed': fd, 'accn': a} for e, v, f, fd, a in covers]}}}}}


def bridge(shares=60e6, fy='2025-12-31'):
    return {'shares': shares, 'shares_source': f'diluted weighted average, FY {fy}', 'balance_date': fy}


class LatestCover(unittest.TestCase):
    def test_latest_filing_wins_and_classes_on_one_cover_are_summed(self):
        p = payload(('2026-02-19', 98e6, '10-K', '2026-02-23', 'a1'),
                    ('2026-11-06', 90e6, '10-Q', '2026-11-10', 'a2'),
                    ('2026-11-06', 10e6, '10-Q', '2026-11-10', 'a2'))
        self.assertEqual(sc.latest_cover_count(p), (100e6, '2026-11-06', '10-Q'))

    def test_no_cover_facts(self):
        self.assertIsNone(sc.latest_cover_count({'facts': {}}))


class UpdateBridge(unittest.TestCase):
    def test_merger_after_year_end_uses_the_later_cover_count(self):
        b = sc.update_bridge(bridge(), payload(('2026-11-06', 98e6, '10-Q', '2026-11-10', 'a')))
        self.assertEqual(b['shares'], 98e6)
        self.assertEqual(b['shares_diluted_fy'], 60e6)
        self.assertIn('changed after the fiscal year', b['shares_source'])

    def test_small_gap_keeps_the_diluted_count(self):
        b = sc.update_bridge(bridge(), payload(('2026-11-06', 70e6, '10-Q', '2026-11-10', 'a')))
        self.assertEqual(b['shares'], 60e6)

    def test_cover_dated_before_year_end_is_ignored(self):
        b = sc.update_bridge(bridge(), payload(('2025-10-31', 98e6, '10-Q', '2025-11-04', 'a')))
        self.assertEqual(b['shares'], 60e6)

    def test_no_cover_count_keeps_the_diluted_count(self):
        """Multi-class companies tag cover counts by class (absent from CompanyFacts): never guess from the market."""
        b = sc.update_bridge(bridge(12.2e9), {'facts': {}})
        self.assertEqual(b['shares'], 12.2e9)


class ApplyMarket(unittest.TestCase):
    def test_domestic_ignores_the_market_count(self):
        self.assertEqual(sc.apply_market(bridge(12.2e9), 5.9e9, foreign=False)['shares'], 12.2e9)

    def test_foreign_ads_ratio(self):
        b = sc.apply_market(bridge(3.25e9), 3.15e8, foreign=True)
        self.assertAlmostEqual(b['shares'], 3.25e8)
        self.assertIn('1 ADS = 10', b['shares_source'])

    def test_missing_sec_count_uses_market(self):
        self.assertEqual(sc.apply_market(bridge(None), 5e6, foreign=False)['shares'], 5e6)


def flows(tag_vals, balance=None):
    us = {tag: {'units': {'USD': [{'start': f'{y}-01-01', 'end': f'{y}-12-31', 'val': v, 'form': '10-K',
                                   'filed': f'{y + 1}-02-20', 'fy': y, 'fp': 'FY'} for y, v in vals.items()]}}
          for tag, vals in tag_vals.items()}
    if balance is not None:
        us['MinorityInterest'] = {'units': {'USD': [{'end': '2025-12-31', 'val': balance, 'form': '10-K',
                                                     'filed': '2026-02-20', 'fy': 2025, 'fp': 'FY'}]}}
    return {'facts': {'us-gaap': us}}


ENDS = ['2023-12-31', '2024-12-31', '2025-12-31']


class Minority(unittest.TestCase):
    def test_up_c_partners_profit_share_grosses_up_the_share_count(self):
        """PJT Partners: outside partners take ~44% of consolidated profit."""
        p = flows({'NetIncomeLossAttributableToNoncontrollingInterest': {2023: 64, 2024: 104, 2025: 130},
                   'ProfitLoss': {2023: 146, 2024: 238, 2025: 310}}, balance=700.0)
        m = sc.minority_info(p, ENDS)
        self.assertAlmostEqual(m['share'], 104 / 238)
        b = sc.apply_minority({**bridge(40e6), 'net_debt': 0.0, 'minority': m})
        self.assertAlmostEqual(b['shares'], 40e6 / (1 - 104 / 238))
        self.assertEqual(b['net_debt'], 0.0)                 # never counted twice
        self.assertIn('noncontrolling', b['shares_source'])
        self.assertAlmostEqual(sc.apply_minority(b)['shares'], 40e6 / (1 - 104 / 238))    # applied once

    def test_unmeasurable_profit_share_deducts_book_value(self):
        p = flows({'NetIncomeLossAttributableToNoncontrollingInterest': {2025: 5},
                   'ProfitLoss': {2025: -50}}, balance=2e9)
        b = sc.apply_minority({**bridge(), 'net_debt': 1e9, 'minority': sc.minority_info(p, ENDS)})
        self.assertEqual(b['net_debt'], 3e9)
        self.assertEqual(b['shares'], 60e6)

    def test_no_minority_interest_changes_nothing(self):
        b = sc.apply_minority({**bridge(), 'net_debt': 1e9, 'minority': sc.minority_info({'facts': {}}, ENDS)})
        self.assertEqual((b['shares'], b['net_debt']), (60e6, 1e9))

    def test_apply_market_applies_it(self):
        m = {'share': 0.5, 'years': 3, 'book': None}
        self.assertEqual(sc.apply_market({**bridge(10e6), 'net_debt': 0.0, 'minority': m}, None, False)['shares'], 20e6)


class Stale(unittest.TestCase):
    def test_old_filings_are_refused(self):
        self.assertIn('2016-06-30', sc.stale_blocker('2016-06-30', today=date(2026, 12, 2)))
        self.assertIsNone(sc.stale_blocker('2025-06-30', today=date(2026, 12, 2)))
        self.assertIsNone(sc.stale_blocker(None))


if __name__ == '__main__':
    unittest.main()
