"""Universal engine, step 1: a baseline survey of the SEC universe outside the Top 25 (measurement only).

  python -m validation.universe_survey --drawn 300        # writes validation/results/universe_survey.{json,csv}

Draws a fixed random sample of NYSE/Nasdaq companies (one listing per company, seed 2026, the same order as
validation/universe_coverage.py, so its 78 companies are the first ones here) and runs each through the path the
dashboard would take with its default inputs:

  FCFF companies       SEC history and bridge (validation.top25_check.check), then the dashboard's automatic WACC
                       (live 10-year Treasury, Damodaran ERP, industry beta, synthetic-rating cost of debt, 25% tax)
  banks and insurers   the equity engine with the tested default: Ke = rf + 1.0 x ERP, excess returns end after year 10
  REITs, holdings      out of scope by design

Every company ends in one bucket (VALUED, BLOCKED, MARKET_DATA, OUT_OF_SCOPE, ERROR). For valued companies the base
value is compared with the market price: value / price is the main sanity measure of the engine outside the Top 25.
Nothing here decides a model change; it ranks the causes of refusals and implausible values to plan the work.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import sys
import traceback
from collections import Counter
from datetime import date

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from validation.top25_check import TOP_25, check  # noqa: E402

RESULTS = os.path.join(_ROOT, 'validation', 'results')
G = 0.025                     # the dashboard's default terminal growth
IMPLAUSIBLE = (1 / 3, 3.0)    # value / price outside this band is flagged for review, not judged wrong


def sample(n, seed=2026):
    first = {}
    with open(os.path.join(_ROOT, 'data', 'sec_companies.csv')) as fh:
        for r in csv.DictReader(fh):
            if r.get('exchange') in ('NYSE', 'Nasdaq') and r['ticker'] not in TOP_25:
                cur = first.get(r['cik'])
                if cur is None or (len(r['ticker']), r['ticker']) < (len(cur), cur):
                    first[r['cik']] = r['ticker']
    pool = sorted(first.values())
    random.Random(seed).shuffle(pool)
    return pool[:n]


def reason_key(text):
    """Short, stable label for a refusal reason: first sentence, numbers and tickers removed."""
    s = (text or '').split(' | ')[0].split('. ')[0]
    s = re.sub(r'\$?[\d.,]+%?', '#', s)
    s = re.sub(r'\b[A-Z]{1,5}(-[A-Z])?\b(?= is not)', 'TICKER', s)
    return s.strip()[:120] or 'unspecified'


def fcff_value(ticker, row, rf, erp):
    """Base value per share with the dashboard's automatic WACC; fills wacc fields on `row`."""
    from intrinsic import forecast as dm
    from intrinsic.inputs import load_inputs
    from intrinsic.wacc_calculator import calculate_wacc
    from intrinsic.wacc_data import obtener_datos_wacc
    from intrinsic.wacc_inputs import cost_of_debt, marginal_tax_rate

    w = obtener_datos_wacc(ticker)
    cov = w.get('interest_coverage')
    kd, _ = cost_of_debt(rf, cov['coverage'] if cov else None)
    if kd is None:
        kd = rf + 0.0111
    res = calculate_wacc(risk_free_rate=rf, beta=w['beta_default'], equity_risk_premium=erp, cost_of_debt=kd,
                         tax_rate=marginal_tax_rate()[0], market_equity=w['market_equity'],
                         total_debt=w['total_debt'])
    from intrinsic.share_count import apply_market, stale_blocker
    data = load_inputs(ticker)
    br = data['bridge']
    stale = stale_blocker(br.get('balance_date'))
    if stale:
        row['valuation_error'] = stale
        return None
    sec_shares = br['shares']
    apply_market(br, w.get('shares'), data.get('foreign'))      # exactly what the dashboard does
    shares = br['shares']
    row.update(shares_source=br.get('shares_source'), sec_to_market_shares=(round(sec_shares / w['shares'], 3)
                                                                            if sec_shares and w.get('shares') else None))
    out = dm.run(data['history'], wacc=res['wacc'], terminal_growth=G, net_debt=br['net_debt'], shares=shares,
                 scenario='base', rd_life=data['rd_life'], rd_life_note=data['rd_note'],
                 industry_margin=data.get('industry_margin'))
    row.update(wacc=round(res['wacc'], 4), beta=round(w['beta_default'], 3), beta_source=w.get('beta_default_source'),
               industry=(w.get('beta_bottom_up') or {}).get('industry'), market_price=w.get('market_price'),
               market_cap_b=round(w['market_equity'] / 1e9, 3), shares_from_market=not sec_shares)
    if 'valuation' not in out:
        row['valuation_error'] = out.get('valuation_error') or 'no valuation at company WACC'
        return None
    return out['valuation']['intrinsic_price']


def equity_value(ticker, row, model, rf, erp):
    """Banks and insurers: base midpoint per share with the app's tested defaults."""
    from intrinsic import bank_model as bm
    from intrinsic.bank_inputs import load_bank_inputs
    from intrinsic.insurance_inputs import load_insurance_inputs
    from intrinsic.market_data import obtener_mercado

    mkt = obtener_mercado(ticker)
    if mkt.get('currency') not in (None, 'USD'):
        raise ValueError(f"market data in {mkt.get('currency')}")
    data = (load_insurance_inputs(ticker, market={'price': mkt.get('price'), 'market_cap': mkt.get('market_cap')})
            if model == 'insurance_equity' else load_bank_inputs(ticker))
    shares = data.get('shares') or mkt.get('shares')
    ke = rf + 1.0 * erp
    out = bm.run(data['history'], ke, G, shares, 'base', None, data.get('portfolio') or 0.0)
    row.update(ke=round(ke, 4), market_price=mkt.get('price'),
               market_cap_b=round(mkt['market_cap'] / 1e9, 3) if mkt.get('market_cap') else None,
               years_of_history=len(data['history']), shares_from_market=not data.get('shares'))
    if out['status'] != 'OK':
        row['blockers'] = ' | '.join(out['assumptions']['blockers'])
        return None
    row['roe_long'] = round(out['assumptions']['drivers'].get('roe_long', {}).get('value') or 0, 4) or None
    return out['midpoint']


def survey_one(ticker, rf, erp):
    from intrinsic.inputs import DataUnavailable
    row = check(ticker, 0.09, G)
    res = row['result']
    model = row.get('sector_model')
    if res == 'NOT_FCFF' and model in ('bank_equity', 'insurance_equity'):
        row['engine'] = ('insurer' if model == 'insurance_equity' else
                         'broker' if str(row.get('sic')) == '6211' else 'bank')
        try:
            v = equity_value(ticker, row, model, rf, erp)
            row['bucket'] = 'VALUED' if v is not None else 'BLOCKED'
            row['reason'] = None if v is not None else reason_key(row.get('blockers'))
        except DataUnavailable as exc:
            row.update(bucket='BLOCKED', reason=reason_key(str(exc)), detail=str(exc)[:300])
            return row
        except Exception as exc:
            row.update(bucket='MARKET_DATA', reason=reason_key(f'{type(exc).__name__}: {exc}'),
                       detail=f'{type(exc).__name__}: {exc}'[:300], trace=traceback.format_exc(limit=4))
            return row
    elif res == 'NOT_FCFF':
        row.update(engine=None, bucket='OUT_OF_SCOPE', reason=(row.get('detail') or '').split(':')[0])
        return row
    elif res in ('OK', 'DEGRADED', 'NEEDS_MARKET_SHARES'):
        row['engine'] = 'fcff'
        try:
            v = fcff_value(ticker, row, rf, erp)
            row['bucket'] = 'VALUED' if v is not None else 'BLOCKED'
            row['reason'] = None if v is not None else reason_key(row.get('valuation_error'))
        except Exception as exc:
            row.update(bucket='MARKET_DATA', reason=reason_key(f'{type(exc).__name__}: {exc}'),
                       detail=f'{type(exc).__name__}: {exc}'[:300], trace=traceback.format_exc(limit=4))
            return row
    elif res == 'BLOCKED' or (res == 'ERROR_DATA' and (row.get('detail') or '').startswith(('DataUnavailable',
                                                                                           'LookupError'))):
        row.update(engine='fcff' if model == 'fcff' else model, bucket='BLOCKED',
                   reason=reason_key(row.get('blockers') or row.get('valuation_error') or row.get('detail')))
        return row
    else:
        row.update(engine=model, bucket='ERROR', reason=reason_key(row.get('detail')))
        return row
    if row['bucket'] == 'VALUED':
        row['value'] = round(v, 4)
        p = row.get('market_price')
        row['value_to_price'] = round(v / p, 4) if p else None
    return row


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return None if not n else (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)


def summarise(rows):
    out = {'drawn': len(rows), 'buckets': dict(Counter(r['bucket'] for r in rows))}
    for eng in ('fcff', 'bank', 'broker', 'insurer'):
        rs = [r for r in rows if r.get('engine') == eng]
        vp = [r['value_to_price'] for r in rs if r.get('value_to_price') is not None]
        neg = [v for v in vp if v <= 0]
        out[eng] = {
            'companies': len(rs), 'buckets': dict(Counter(r['bucket'] for r in rs)),
            'valued_share': round(sum(r['bucket'] == 'VALUED' for r in rs) / max(1, len(rs)), 3),
            'value_to_price': {'n': len(vp), 'median': median(vp),
                               'share_above_price': round(sum(v > 1 for v in vp) / max(1, len(vp)), 3),
                               'share_zero_or_negative': round(len(neg) / max(1, len(vp)), 3),
                               'share_outside_third_to_3x': round(sum(not (IMPLAUSIBLE[0] <= v <= IMPLAUSIBLE[1])
                                                                      for v in vp) / max(1, len(vp)), 3)},
            'refusal_reasons': Counter(r['reason'] for r in rs if r['bucket'] != 'VALUED').most_common(),
        }
    out['out_of_scope'] = Counter(r['reason'] for r in rows if r['bucket'] == 'OUT_OF_SCOPE').most_common()
    out['market_data_failures'] = Counter(r['reason'] for r in rows if r['bucket'] == 'MARKET_DATA').most_common()
    out['errors'] = [(r['ticker'], r.get('reason')) for r in rows if r['bucket'] == 'ERROR']
    valued = [r for r in rows if r.get('value_to_price') is not None]
    out['most_extreme'] = [(r['ticker'], r.get('engine'), r['value_to_price'])
                           for r in sorted(valued, key=lambda r: r['value_to_price'])[:8]] + \
                          [(r['ticker'], r.get('engine'), r['value_to_price'])
                           for r in sorted(valued, key=lambda r: -r['value_to_price'])[:8]]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--drawn', type=int, default=300, help='companies drawn (all sectors)')
    ap.add_argument('--seed', type=int, default=2026)
    args = ap.parse_args()
    from intrinsic.wacc_inputs import equity_risk_premium, risk_free_rate
    rf, rf_note = risk_free_rate()
    erp, erp_note = equity_risk_premium()
    print(f'rf {rf:.4f} ({rf_note}); ERP {erp:.4f} ({erp_note})', flush=True)
    rows = []
    for i, ticker in enumerate(sample(args.drawn, args.seed), 1):
        try:
            row = survey_one(ticker, rf, erp)
        except Exception as exc:          # never lose the run to one company
            row = {'ticker': ticker, 'bucket': 'ERROR', 'reason': reason_key(f'{type(exc).__name__}: {exc}'),
                   'trace': traceback.format_exc(limit=4)}
        rows.append(row)
        vp = row.get('value_to_price')
        print(f"{i:>3} {ticker:<7}{row['bucket']:<13}{str(row.get('engine') or ''):<8}"
              f"{(f'{vp:6.2f}x' if vp is not None else ''):<9}{str(row.get('company', ''))[:26]:<27}"
              f"{row.get('reason') or ''}"[:200], flush=True)
    summary = summarise(rows)
    summary.update(seed=args.seed, run_date=date.today().isoformat(), rf=rf, erp=erp, terminal_growth=G)
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, 'universe_survey.json'), 'w') as fh:
        json.dump({'summary': summary, 'rows': rows}, fh, indent=1, default=str)
    keys = ['ticker', 'company', 'sic', 'engine', 'bucket', 'reason', 'result', 'status', 'value', 'market_price',
            'value_to_price', 'wacc', 'ke', 'beta', 'beta_source', 'industry', 'market_cap_b', 'years_of_history',
            'growth_y1', 'margin_start', 'margin_target', 'shares_from_market', 'shares_source', 'sec_to_market_shares', 'degradations', 'blockers', 'detail']
    with open(os.path.join(RESULTS, 'universe_survey.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
        wr.writeheader()
        wr.writerows(rows)
    print('\nSummary:', json.dumps(summary, indent=1, default=str))


if __name__ == '__main__':
    main()
