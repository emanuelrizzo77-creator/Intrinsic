"""Valuation routing by SEC industry (intrinsic/sector_routing.py)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intrinsic.sector_routing import classify_sic, refine_unclassified  # noqa: E402


def deposits(val, form='10-K'):
    return {'facts': {'us-gaap': {'Deposits': {'units': {'USD': [
        {'end': '2025-12-31', 'val': val, 'form': form, 'filed': '2026-02-20'}]}}}}}


class ClassifySic(unittest.TestCase):
    def test_regulated_utilities_are_out_of_scope(self):
        for sic in (4911, '4924', 4931, 4932, 4939, 4941, 4991, 4900):
            self.assertEqual(classify_sic(sic).model, 'utility_regulated', sic)

    def test_pipelines_and_waste_stay_on_fcff(self):
        for sic in (4922, 4923, 4953):
            self.assertEqual(classify_sic(sic).model, 'fcff', sic)

    def test_brokers_use_the_equity_engine_and_commodity_trusts_are_out(self):
        self.assertEqual(classify_sic(6211).model, 'bank_equity')
        self.assertIn('Broker', classify_sic(6211).category)
        self.assertEqual(classify_sic(6221).model, 'commodity_trust')
        self.assertEqual(classify_sic(6282).model, 'fcff')          # asset managers stay on FCFF

    def test_existing_routes_unchanged(self):
        self.assertEqual(classify_sic(6022).model, 'bank_equity')
        self.assertEqual(classify_sic(6331).model, 'insurance_equity')
        self.assertEqual(classify_sic(6798).model, 'reit_affo')
        self.assertEqual(classify_sic(7372).model, 'fcff')
        self.assertEqual(classify_sic(None).model, 'unclassified')


class RefineUnclassified(unittest.TestCase):
    def test_no_sic_with_deposits_is_a_bank(self):
        self.assertEqual(refine_unclassified(classify_sic(None), deposits(30e9)).model, 'bank_equity')

    def test_funds_without_deposits_stay_unclassified(self):
        self.assertEqual(refine_unclassified(classify_sic(None), {'facts': {'us-gaap': {}}}).model, 'unclassified')
        self.assertEqual(refine_unclassified(classify_sic(None), deposits(5e9, form='N-CSR')).model, 'unclassified')

    def test_classified_companies_are_not_touched(self):
        self.assertEqual(refine_unclassified(classify_sic(7372), deposits(30e9)).model, 'fcff')


class BankSharesFallback(unittest.TestCase):
    """A cover-page count older than the latest fiscal year is not used (Interactive Brokers: 2011)."""

    def load(self, cover):
        from unittest import mock
        from intrinsic import bank_inputs as bi
        rows = [{'Fiscal year end': f'{y}-12-31', 'Net income': 1.0, 'Net income to common': 1.0, 'Common equity': 10.0, 'Total equity': 10.0,
                 'Total assets': 100.0, 'ROE': 0.1, 'Diluted shares': 440e6, 'Total payout': 0.3} for y in range(2020, 2026)]
        with mock.patch.object(bi, 'lookup_cik', return_value=(1, 'X')), \
                mock.patch.object(bi, 'submissions_cached', return_value={'sic': '6211'}), \
                mock.patch.object(bi, 'companyfacts_cached', return_value={}), \
                mock.patch.object(bi, 'build_history', return_value=(rows, {})), \
                mock.patch.object(bi, 'latest_shares', return_value=cover):
            return bi.load_bank_inputs('X')

    def test_stale_cover_count_falls_back_to_diluted(self):
        d = self.load((42e6, '2011-02-28', 'cover'))
        self.assertEqual(d['shares'], 440e6)
        self.assertIn('diluted', d['shares_source'])

    def test_current_cover_count_is_kept(self):
        self.assertEqual(self.load((450e6, '2026-02-20', 'cover'))['shares'], 450e6)


if __name__ == '__main__':
    unittest.main()
