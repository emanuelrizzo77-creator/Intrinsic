"""Share count for value per share: keep it current, and refuse filings too old to describe the company.

The engine divides equity value by the SEC diluted weighted-average share count of the latest fiscal year. That
count is stale when shares changed a lot after the year end (a merger paid in stock, a split or reverse split, a
large issuance). The universe survey (validation/results/universe_survey.json) found Waters, Skyworks and Terex
valued on their pre-merger counts.

`latest_cover_count(payload)`: the most recent dei:EntityCommonStockSharesOutstanding of any SEC filing (10-K or
10-Q cover page), summed over the classes reported on that cover. Only SEC data is used, so it is point-in-time
safe with sec_data.payload_as_of. Multi-class companies whose cover counts are tagged by class dimension (Alphabet)
have no such fact in CompanyFacts and keep their diluted count; the market's count is not used to choose, because
Yahoo Finance often counts one class only.

`update_bridge(bridge, payload)`: replaces the diluted count by that cover count when it is dated after the fiscal
year end and differs from it by more than BAND (small gaps are dilution and timing, and the diluted count stays).
"""
from __future__ import annotations

from datetime import date

BAND = (2 / 3, 1.5)
STALE_DAYS = 730          # latest SEC fiscal year older than this: the history no longer describes the company


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0


def latest_cover_count(payload):
    """(shares, date, form) of the latest cover-page share count in `payload`, or None."""
    recs = (payload.get('facts', {}).get('dei', {}).get('EntityCommonStockSharesOutstanding', {})
            .get('units', {}).get('shares', []))
    by_filing = {}
    for r in recs:
        if _num(r.get('val')) and r.get('end') and r.get('accn'):
            key = (r.get('filed') or '', r['end'], r['accn'])
            by_filing.setdefault(key, {'form': r.get('form'), 'vals': set()})['vals'].add(r['val'])
    if not by_filing:
        return None
    filed, end, _ = max(by_filing)
    f = by_filing[(filed, end, _)]
    return float(sum(f['vals'])), end, f['form']


def update_bridge(bridge, payload):
    """Use the latest SEC cover count when shares changed materially after the fiscal year end. Mutates `bridge`."""
    sec, fy_end = bridge.get('shares'), bridge.get('balance_date')
    cover = latest_cover_count(payload)
    if not (_num(sec) and cover and fy_end) or str(cover[1])[:10] <= str(fy_end)[:10]:
        return bridge
    count, when, form = cover
    if BAND[0] <= count / sec <= BAND[1]:
        return bridge
    bridge['shares_diluted_fy'] = sec
    bridge['shares'] = count
    bridge['shares_source'] = (f'SEC cover page of the {form} ({when}): shares changed after the fiscal year '
                               f'({sec / 1e6:,.1f} M diluted average in FY {fy_end} vs {count / 1e6:,.1f} M now: '
                               'merger, issuance, split or buyback)')
    return bridge


def apply_market(bridge, market_shares, foreign):
    """Shares per traded unit, as the dashboard uses them. Mutates `bridge`.

    Foreign filers trade as ADSs: value per traded share = value per ordinary share x ordinary shares per ADS, with
    the ADS ratio inferred from the SEC and market counts. With no SEC count the market count is used (flagged)."""
    from intrinsic.foreign_filers import ads_ratio
    if foreign and bridge.get('shares') and market_shares:
        n = ads_ratio(bridge['shares'], market_shares)
        if n is None:
            bridge['shares'] = float(market_shares)
            bridge['shares_source'] = ('market data: SEC ordinary shares and traded shares do not reconcile to a '
                                       'whole ADS ratio — per-share values use the market count; verify')
        elif n != 1:
            bridge['shares'] = bridge['shares'] / n
            bridge['shares_source'] += f'; per traded ADS (1 ADS = {n:g} ordinary shares, from SEC vs market counts)'
    if not bridge.get('shares') and market_shares:
        bridge['shares'] = float(market_shares)
        bridge['shares_source'] = 'market data (SEC reports shares by class only) — verify share class'
    return bridge


def stale_blocker(balance_date, today=None):
    """Reason to refuse when the latest SEC fiscal year is too old to value today's company, else None."""
    if not balance_date:
        return None
    end = date.fromisoformat(str(balance_date)[:10])
    age = ((today or date.today()) - end).days
    if age > STALE_DAYS:
        return (f'The latest SEC annual report is for the fiscal year ending {end.isoformat()}, {age / 365.25:.1f} '
                'years ago: the filings no longer describe the company today, so it is not valued.')
    return None
