"""Out-of-sample test of the bank and insurer equity engine, as frozen in validation/results/bank_engine_design.json.

  INTRINSIC_SEC_USER_AGENT="Intrinsic you@example.com" python validation/bank_engine_test.py run   # downloads, cached
  python validation/bank_engine_test.py analyse                                                       # tables only

Part A  ROE forecast: the engine's base ROE path (start = mean of last 3 ROE, long run = median ROE, fade 0.75 a
        year) against realised ROE as first reported, and three flat benchmarks. Pass criteria A1-A4 and a train/test
        check of the fade speed, exactly as written in the design file.
Part B  value / price at each 10-K (point-in-time SEC facts, price two trading days after filing, CAPM cost of equity
        with that day's Treasury and that year's ERP) against later returns minus SPY.

Every company-year is rebuilt from the facts filed by its own original 10-K (sec_data.payload_as_of), so origins
see only what was public then and realised ROE is the first reported figure.
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
from datetime import date, timedelta

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from validation.verdict_backtest import (  # noqa: E402
    ERP_FILE, bootstrap_by_company, erp_for, log_excess, mean, median_, on_or_after, original_10k_filings,
    quantile_buckets, spearman, split_factor_after, total_return, yahoo_history)

RESULTS = os.path.join(_ROOT, 'validation', 'results')
DESIGN = os.path.join(RESULTS, 'bank_engine_design.json')
ROWS_CSV = os.path.join(RESULTS, 'bank_engine_rows.csv')
SUMMARY = os.path.join(RESULTS, 'bank_engine_validation.json')
FIRST_END, LAST_END = date(2012, 6, 30), date(2020, 12, 31)
HORIZONS = (1, 2, 3, 4, 5)
RETURN_YEARS = (1, 3, 5)
FADE = 0.75                 # the engine's assumption (intrinsic.bank_model.FADE), tested here
CLIP = 0.50                 # forecast errors clipped to ±50 ROE points before averaging
MIN_EQUITY = 100e6
G = 0.025
EXCHANGES = {'NYSE', 'Nasdaq'}
BENCHMARKS = ('random_walk', 'mean_3y', 'hist_median')
FIELDS = (['cik', 'ticker', 'kind', 'fy_end', 'filed', 'status', 'detail', 'roe_last', 'roe_start', 'roe_long',
           'roe_median', 'common_equity']
          + [f'roe_real_{h}y' for h in HORIZONS]
          + ['price_date', 'price', 'shares', 'rf', 'erp', 'beta', 'ke', 'value_ri', 'value_ddm', 'value_mid',
             'value_to_price']
          + [f'{k}_{y}y' for y in RETURN_YEARS for k in ('ret', 'spy', 'xs')])


# ------------------------------------------------------------------ pure helpers (unit-tested)

def model_roe(roe_start, roe_long, h, fade=FADE):
    """Engine's ROE in year h: fades from the starting level toward the long-run level."""
    return roe_long + (roe_start - roe_long) * fade ** h


def forecast(row, method, h, fade=FADE):
    if method == 'model':
        return model_roe(row['roe_start'], row['roe_long'], h, fade)
    return {'random_walk': row['roe_last'], 'mean_3y': row['roe_start'], 'hist_median': row['roe_median']}[method]


def clipped_error(fc, real, clip=CLIP):
    if fc is None or real is None:
        return None
    return max(-clip, min(clip, fc - real))


def mae(rows, method, h, fade=FADE):
    errs = [clipped_error(forecast(r, method, h, fade), r.get(f'roe_real_{h}y')) for r in rows]
    errs = [abs(e) for e in errs if e is not None]
    return sum(errs) / len(errs) if errs else None


def bias(rows, method, h, fade=FADE):
    errs = [clipped_error(forecast(r, method, h, fade), r.get(f'roe_real_{h}y')) for r in rows]
    errs = [e for e in errs if e is not None]
    return sum(errs) / len(errs) if errs else None


def same_fiscal_year(ends, target):
    """The fiscal year end in `ends` that is `target` give or take 20 days (52/53-week years), or None."""
    for e in ends:
        if abs((e - target).days) <= 20:
            return e
    return None


# ------------------------------------------------------------------ data

def universe():
    from validation.calibrate_fade import company_series
    from intrinsic.sector_routing import classify_sic
    series_dir = os.path.join(_ROOT, '.intrinsic_cache', 'series27')
    listed = {}
    with open(os.path.join(_ROOT, 'data', 'sec_companies.csv')) as fh:
        for r in csv.DictReader(fh):
            if r.get('exchange') in EXCHANGES:
                listed.setdefault(int(r['cik']), r['ticker'].replace('.', '-'))
    out = []
    for f in sorted(os.listdir(series_dir)):
        cik = int(f[:-5])
        if cik not in listed:
            continue
        model = classify_sic(company_series(cik).get('sic')).model
        if model in ('bank_equity', 'insurance_equity'):
            out.append((cik, listed[cik], 'bank' if model == 'bank_equity' else 'insurer',
                        company_series(cik).get('sic')))
    return out


def history_as_of(payload, filed, kind):
    """(rows, separate, blockers) the app's loader would build from the facts filed by `filed`."""
    from intrinsic.bank_inputs import build_history
    from intrinsic.insurance_inputs import insurance_history
    from intrinsic.sec_data import is_number, payload_as_of
    pit = payload_as_of(payload, filed)
    if kind == 'insurer':
        rows, _, separate, _, blockers = insurance_history(pit)
        return rows, separate, blockers, pit
    rows, _ = build_history(pit)
    blockers = []
    if len(rows) < 4:
        blockers.append('fewer than 4 annual periods')
    if rows and (not is_number(rows[-1].get('Common equity')) or rows[-1]['Common equity'] <= 0):
        blockers.append('common equity not positive')
    if rows and not is_number(rows[-1].get('Net income to common')):
        blockers.append('missing net income to common')
    if len([r for r in rows if is_number(r.get('ROE'))]) < 3:
        blockers.append('fewer than 3 ROE values')
    return rows, False, blockers, pit


def company_rows(cik, ticker, kind, sic, payload, prices, tnx, spy, erp_table, betas):
    from intrinsic import bank_model as bm
    from intrinsic.bank_inputs import latest_shares
    from intrinsic.sec_data import is_number
    filings = original_10k_filings(payload)
    ends = sorted(filings)
    vintage = {}                       # fiscal year end -> (rows, separate, blockers, pit) as of its own 10-K
    out = []
    for e in ends:
        if FIRST_END <= e <= LAST_END + timedelta(days=round(365.25 * 5) + 20):
            vintage[e] = history_as_of(payload, filings[e], kind)
    for e in ends:
        if not FIRST_END <= e <= LAST_END:
            continue
        row = {'cik': cik, 'ticker': ticker, 'kind': kind, 'fy_end': e.isoformat(), 'filed': filings[e].isoformat()}
        rows, separate, blockers, pit = vintage[e]
        if blockers or not rows:
            out.append({**row, 'status': 'BLOCKED', 'detail': '; '.join(blockers)[:160] or 'no rows'})
            continue
        if rows[-1]['Fiscal year end'] != e.isoformat():
            out.append({**row, 'status': 'NO_DATA', 'detail': 'latest year in the point-in-time history is not this FY'})
            continue
        if rows[-1]['Common equity'] < MIN_EQUITY:
            out.append({**row, 'status': 'SMALL', 'detail': 'common equity below $100M'})
            continue
        roes = [r['ROE'] for r in rows if is_number(r.get('ROE'))]
        a = bm.derive_assumptions(rows, 0.09, G, 'base')['drivers']      # cost of equity does not enter base ROE
        row.update(status='OK', roe_last=roes[-1], roe_start=a['roe_start']['value'], roe_long=a['roe_long']['value'],
                   roe_median=median_(roes), common_equity=rows[-1]['Common equity'])
        for h in HORIZONS:                               # realised ROE as first reported in year e+h's own 10-K
            eh = same_fiscal_year(ends, e + timedelta(days=round(365.25 * h)))
            real = None
            if eh and eh in vintage:
                rh = [r for r in vintage[eh][0] if r['Fiscal year end'] == eh.isoformat()]
                if rh and is_number(rh[0].get('ROE')):
                    real = rh[0]['ROE']
            row[f'roe_real_{h}y'] = real
        # Part B: value / price at the filing date
        start = filings[e] + timedelta(days=2)
        px = on_or_after(prices['close'], start) if prices and prices['close'] else None
        if px and (px[0] - start).days <= 10:
            pdate = px[0]
            price = px[1] * split_factor_after(prices['splits'], pdate)
            shares, sdate, _ = latest_shares(pit)
            t = on_or_after(tnx, pdate)
            rf = t[1] / 100 if t and (t[0] - pdate).days <= 10 else None
            erp = erp_for(pdate, erp_table)
            beta = betas(kind, sic, rows[-1].get('Total assets'))
            if shares and sdate and int(sdate[:4]) >= e.year and rf is not None and erp is not None and beta:
                ke = rf + beta * erp
                portfolio = (rows[-1].get('Equity portfolio (after tax)') or 0.0) if kind == 'insurer' else 0.0
                res = bm.run(rows, ke, G, shares, 'base', None, portfolio, persist=True)   # engine as frozen
                row.update(price_date=pdate.isoformat(), price=price, shares=shares, rf=rf, erp=erp, beta=beta, ke=ke)
                if res['status'] == 'OK':
                    row.update(value_ri=res['excess_return']['per_share'], value_ddm=res['ddm']['per_share'],
                               value_mid=res['midpoint'], value_to_price=res['midpoint'] / price)
                    for y in RETURN_YEARS:
                        r, m = total_return(prices['adj'], pdate, y), total_return(spy, pdate, y)
                        row[f'ret_{y}y'], row[f'spy_{y}y'] = r, m
                        row[f'xs_{y}y'] = r - m if r is not None and m is not None else None
        out.append(row)
    return out


def beta_lookup():
    from intrinsic.industry_beta import industry_for_sic, load_industry_betas
    table = load_industry_betas()

    def beta(kind, sic, total_assets):
        if kind == 'insurer':
            name = industry_for_sic(sic)[0] or 'Insurance (General)'
        else:
            name = ('Bank (Money Center)' if isinstance(total_assets, (int, float)) and total_assets >= 500e9
                    else 'Banks (Regional)')
        try:
            return float((table.get(name) or {})['levered_beta'])
        except (KeyError, TypeError, ValueError):
            return None
    return beta


def run(limit=None):
    from intrinsic.sec_data import companyfacts_cached
    if '@' not in os.environ.get('INTRINSIC_SEC_USER_AGENT', ''):
        raise SystemExit('Set INTRINSIC_SEC_USER_AGENT="Intrinsic you@example.com" (SEC requires a contact)')
    with open(ERP_FILE) as fh:
        erp_table = json.load(fh)
    spy, tnx = yahoo_history('SPY')['adj'], yahoo_history('^TNX')['close']
    betas = beta_lookup()
    uni = universe()[:limit] if limit else universe()
    done = set()
    if os.path.exists(ROWS_CSV):
        with open(ROWS_CSV) as fh:
            done = {int(r['cik']) for r in csv.DictReader(fh)}
    new_file = not os.path.exists(ROWS_CSV)
    with open(ROWS_CSV, 'a', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction='ignore')
        if new_file:
            wr.writeheader()
        for i, (cik, ticker, kind, sic) in enumerate(uni, 1):
            if cik in done:
                continue
            try:
                payload = companyfacts_cached(cik, max_age_days=3650)
            except Exception as exc:
                wr.writerow({'cik': cik, 'ticker': ticker, 'kind': kind, 'status': 'NO_SEC', 'detail': str(exc)[:160]})
                continue
            try:
                prices = yahoo_history(ticker)
                rows = company_rows(cik, ticker, kind, sic, payload, prices, tnx, spy, erp_table, betas)
            except Exception as exc:                     # never hide: record and continue
                rows = [{'cik': cik, 'ticker': ticker, 'kind': kind, 'status': 'ERROR',
                         'detail': f'{type(exc).__name__}: {exc}'[:160]}]
            if not rows:
                rows = [{'cik': cik, 'ticker': ticker, 'kind': kind, 'status': 'NO_ORIGINS',
                         'detail': 'no original 10-K for fiscal 2012-2020'}]
            for r in rows:
                wr.writerow(r)
            fh.flush()
            print(f'[{i}/{len(uni)}] {kind:7} {ticker:6} {sum(r["status"] == "OK" for r in rows)} origins', flush=True)


# ------------------------------------------------------------------ analysis

def load_rows():
    with open(ROWS_CSV) as fh:
        rows = list(csv.DictReader(fh))
    text = {'cik', 'ticker', 'kind', 'fy_end', 'filed', 'status', 'detail', 'price_date'}
    for r in rows:
        r['cik'] = int(r['cik'])
        for k in FIELDS:
            if k not in text:
                r[k] = float(r[k]) if r.get(k) not in (None, '') else None
    return rows


def part_a(rows):
    out = {'n': len(rows), 'companies': len({r['cik'] for r in rows}), 'by_horizon': {}}
    for h in HORIZONS:
        sub = [r for r in rows if r.get(f'roe_real_{h}y') is not None]
        hz = {'n': len(sub), 'companies': len({r['cik'] for r in sub}),
              'mae': {m: mae(sub, m, h) for m in ('model',) + BENCHMARKS},
              'bias': {m: bias(sub, m, h) for m in ('model',) + BENCHMARKS},
              'median_abs_error_model': median_([abs(clipped_error(forecast(r, 'model', h), r[f'roe_real_{h}y']))
                                                 for r in sub])}
        for b in BENCHMARKS:
            diff = lambda s, b=b: (mae(s, 'model', h) - mae(s, b, h)) if s else None
            hz[f'model_minus_{b}'] = {'value': diff(sub), 'ci95': bootstrap_by_company(sub, diff)}
        out['by_horizon'][f'{h}y'] = hz
    h3, h5 = out['by_horizon'].get('3y'), out['by_horizon'].get('5y')
    ci = lambda h, b: (h or {}).get(f'model_minus_{b}', {}).get('ci95')
    out['criteria'] = {
        'A1': {'pass': bool(ci(h3, 'random_walk') and ci(h3, 'random_walk')[1] < 0), 'detail': ci(h3, 'random_walk')},
        'A2': {'pass': bool(ci(h5, 'random_walk') and ci(h5, 'random_walk')[1] < 0), 'detail': ci(h5, 'random_walk')},
        'A3': {'pass': bool(ci(h5, 'hist_median') and ci(h5, 'hist_median')[0] <= 0), 'detail': ci(h5, 'hist_median')},
        'A4': {'pass': bool(h5 and h5['bias']['model'] is not None and abs(h5['bias']['model']) < 0.02),
               'detail': h5['bias']['model'] if h5 else None},
    }
    return out


def fade_check(rows):
    train = [r for r in rows if r['cik'] % 5]
    test = [r for r in rows if not r['cik'] % 5]
    grid = [round(0.05 * i, 2) for i in range(21)]

    def pooled(s, f):
        vals = [mae(s, 'model', h, f) for h in HORIZONS]
        vals = [v for v in vals if v is not None]
        return sum(vals) / len(vals) if vals else None
    curve = {f: pooled(train, f) for f in grid}
    best = min((f for f in grid if curve[f] is not None), key=lambda f: curve[f])
    sub3 = [r for r in test if r.get('roe_real_3y') is not None]
    diff = lambda s: (mae(s, 'model', 3, best) - mae(s, 'model', 3, FADE)) if s else None
    ci = bootstrap_by_company(sub3, diff)
    return {'train_companies': len({r['cik'] for r in train}), 'test_companies': len({r['cik'] for r in test}),
            'train_curve': curve, 'fitted_fade': best,
            'test_mae_3y': {'fitted': mae(sub3, 'model', 3, best), 'assumed_0.75': mae(sub3, 'model', 3, FADE)},
            'test_fitted_minus_assumed_3y': {'value': diff(sub3), 'ci95': ci},
            'decision': 'replace 0.75' if ci and ci[1] < 0 else 'keep 0.75'}


def part_b(rows):
    ok = [r for r in rows if r.get('value_to_price') is not None and r['value_to_price'] > 0
          and abs(r['value_to_price']) <= 10]
    out = {'n': len(ok), 'companies': len({r['cik'] for r in ok}), 'by_horizon': {}}
    for y in RETURN_YEARS:
        k = f'xs_{y}y'
        sub = [dict(r, lx=log_excess(r[f'ret_{y}y'], r[f'spy_{y}y'])) for r in ok]
        sub = [r for r in sub if r['lx'] is not None]
        if len(sub) < 30:
            continue
        rho = lambda s: spearman([r['value_to_price'] for r in s], [r[k] for r in s])
        qs = quantile_buckets(sub, 'value_to_price', 5)
        cut = qs[0][-1]['value_to_price']
        gap = lambda s: ((mean([r['lx'] for r in s if r['value_to_price'] <= cut]) or 0)
                         - (mean([r['lx'] for r in s if r['value_to_price'] > cut]) or 0))
        out['by_horizon'][f'{y}y'] = {
            'n': len(sub), 'companies': len({r['cik'] for r in sub}),
            'median_excess_all': median_([r[k] for r in sub]),
            'spearman_value_to_price': {'rho': rho(sub), 'ci95': bootstrap_by_company(sub, rho)},
            'quintiles': [{'range': [b[0]['value_to_price'], b[-1]['value_to_price']], 'n': len(b),
                           'median_excess': median_([r[k] for r in b]), 'mean_log_excess': mean([r['lx'] for r in b]),
                           'share_beating_spy': sum(r[k] > 0 for r in b) / len(b)} for b in qs],
            'bottom_quintile_minus_rest': {'value': gap(sub), 'ci95': bootstrap_by_company(sub, gap, reps=500)}}
    p = out['by_horizon'].get('3y', {}).get('spearman_value_to_price', {})
    out['primary_supported'] = bool(p.get('ci95') and p['ci95'][0] > 0)
    return out


def analyse():
    rows = load_rows()
    status = {}
    for r in rows:
        status[r['status']] = status.get(r['status'], 0) + 1
    ok = [r for r in rows if r['status'] == 'OK']
    out = {'design': os.path.relpath(DESIGN, _ROOT), 'origins': len(rows), 'status_counts': status,
           'companies_scored': len({r['cik'] for r in ok}),
           'part_a': {'pooled': part_a(ok), 'banks': part_a([r for r in ok if r['kind'] == 'bank']),
                      'insurers': part_a([r for r in ok if r['kind'] == 'insurer'])},
           'fade_check': fade_check(ok),
           'part_b': {'pooled': part_b(ok), 'banks': part_b([r for r in ok if r['kind'] == 'bank']),
                      'insurers': part_b([r for r in ok if r['kind'] == 'insurer'])}}
    out['part_a']['criteria_passed'] = sum(c['pass'] for c in out['part_a']['pooled']['criteria'].values())
    with open(SUMMARY, 'w') as fh:
        json.dump(out, fh, indent=1, default=str)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'analyse'
    if cmd == 'run':
        run(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    res = analyse()
    a = res['part_a']['pooled']
    print(json.dumps({'status': res['status_counts'], 'criteria': a['criteria'],
                      'mae': {h: v['mae'] for h, v in a['by_horizon'].items()},
                      'fade': {k: res['fade_check'][k] for k in ('fitted_fade', 'test_fitted_minus_assumed_3y',
                                                                 'decision')},
                      'part_b_3y': res['part_b']['pooled']['by_horizon'].get('3y', {}).get('spearman_value_to_price')},
                     indent=1, default=str))
