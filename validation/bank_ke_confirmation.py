"""Confirmation of the bank and insurer cost-of-equity fix on later origins, as frozen in
validation/results/bank_ke_design.json.

  INTRINSIC_SEC_USER_AGENT="Intrinsic you@example.com" python validation/bank_ke_confirmation.py

Values every eligible original 10-K for fiscal 2021-2022 of the bank_engine_test.py universe with the app as it is and
with each candidate (C1 beta 1 + excess returns stop after year 10, C2 beta 1, C3 point-in-time regression beta + stop),
then applies the frozen decision rule in order.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from datetime import date, timedelta

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from validation.bank_engine_test import MIN_EQUITY, beta_lookup, history_as_of, universe  # noqa: E402
from validation.bank_ke_diagnostic import cell_value  # noqa: E402
from validation.verdict_backtest import (  # noqa: E402
    ERP_FILE, bootstrap_by_company, erp_for, log_excess, median_, on_or_after, original_10k_filings, spearman,
    split_factor_after, total_return, yahoo_history)

RESULTS = os.path.join(_ROOT, 'validation', 'results')
ROWS_CSV = os.path.join(RESULTS, 'bank_ke_confirmation_rows.csv')
SUMMARY = os.path.join(RESULTS, 'bank_ke_confirmation.json')
FIRST_END, LAST_END = date(2021, 1, 1), date(2022, 12, 31)
CANDIDATES = ('C1_beta1_compete', 'C2_beta1_persist', 'C3_regression_compete')
SIGNALS = ('app',) + CANDIDATES + ('book_to_price',)
MARGIN = -0.05
FIELDS = (['cik', 'ticker', 'kind', 'fy_end', 'filed', 'status', 'detail', 'price', 'rf', 'erp', 'beta_industry',
           'beta_regression'] + [f'vp_{s}' for s in SIGNALS if s != 'book_to_price'] + ['book_to_price']
          + [f'{k}_{y}y' for y in (1, 3) for k in ('ret', 'spy', 'xs')])


# ------------------------------------------------------------------ pure helpers (unit-tested)

def month_ends(series, before):
    """[(year, month, value)] of the last observation of each calendar month strictly before `before`."""
    out = {}
    for d, v in series:
        if d >= before:
            break
        out[(d.year, d.month)] = v
    return [(y, m, out[(y, m)]) for y, m in sorted(out)]


def regression_beta(stock, market, before, months=60, min_months=36):
    """Blume-adjusted OLS beta of monthly stock returns on market returns over the `months` before `before`."""
    s = {(y, m): v for y, m, v in month_ends(stock, before)}
    k = {(y, m): v for y, m, v in month_ends(market, before)}
    keys = [x for x in sorted(s) if x in k][-(months + 1):]
    pairs = []
    for a, b in zip(keys, keys[1:]):
        if (b[0] * 12 + b[1]) - (a[0] * 12 + a[1]) == 1 and s[a] > 0 and k[a] > 0:
            pairs.append((s[b] / s[a] - 1, k[b] / k[a] - 1))
    if len(pairs) < min_months:
        return None
    xm = sum(p[1] for p in pairs) / len(pairs)
    ym = sum(p[0] for p in pairs) / len(pairs)
    var = sum((p[1] - xm) ** 2 for p in pairs)
    if var <= 0:
        return None
    raw = sum((p[1] - xm) * (p[0] - ym) for p in pairs) / var
    return 0.67 * raw + 0.33


def decide(summary, margin=MARGIN):
    """Frozen rule: first candidate with R1 (rank not worse than the app by more than `margin`) and R2 (25-75% of
    valuations above price) ships; None when no candidate passes."""
    for c in CANDIDATES:
        s = summary['signals'].get(c) or {}
        ci = (s.get('minus_app_3y') or {}).get('ci95')
        share = s.get('share_above_price')
        s['R1'] = bool(ci and ci[0] > margin)
        s['R2'] = share is not None and 0.25 <= share <= 0.75
        if s['R1'] and s['R2']:
            return c
    return None


# ------------------------------------------------------------------ run

def value_rows(cik, ticker, kind, sic, payload, prices, tnx, spy, erp_table, betas):
    from intrinsic.bank_inputs import latest_shares
    from intrinsic.sec_data import is_number
    filings = original_10k_filings(payload)
    out = []
    for e in sorted(filings):
        if not FIRST_END <= e <= LAST_END:
            continue
        row = {'cik': cik, 'ticker': ticker, 'kind': kind, 'fy_end': e.isoformat(), 'filed': filings[e].isoformat()}
        rows, _, blockers, pit = history_as_of(payload, filings[e], kind)
        if blockers or not rows:
            out.append({**row, 'status': 'BLOCKED', 'detail': '; '.join(blockers)[:160] or 'no rows'})
            continue
        if rows[-1]['Fiscal year end'] != e.isoformat():
            out.append({**row, 'status': 'NO_DATA', 'detail': 'latest year in the point-in-time history is not this FY'})
            continue
        if rows[-1]['Common equity'] < MIN_EQUITY:
            out.append({**row, 'status': 'SMALL', 'detail': 'common equity below $100M'})
            continue
        start = filings[e] + timedelta(days=2)
        px = on_or_after(prices['close'], start) if prices and prices['close'] else None
        if not px or (px[0] - start).days > 10:
            out.append({**row, 'status': 'NO_PRICE', 'detail': 'no Yahoo price near the filing date'})
            continue
        pdate = px[0]
        price = px[1] * split_factor_after(prices['splits'], pdate)
        shares, sdate, _ = latest_shares(pit)
        t = on_or_after(tnx, pdate)
        rf = t[1] / 100 if t and (t[0] - pdate).days <= 10 else None
        erp = erp_for(pdate, erp_table)
        b_ind = betas(kind, sic, rows[-1].get('Total assets'))
        if not (shares and sdate and int(sdate[:4]) >= e.year) or rf is None or erp is None or not b_ind:
            out.append({**row, 'status': 'NO_INPUTS', 'detail': 'shares, rates or beta missing at that date'})
            continue
        b_reg = regression_beta(prices['adj'], spy, pdate)
        portfolio = (rows[-1].get('Equity portfolio (after tax)') or 0.0) if kind == 'insurer' else 0.0
        specs = {'app': (rf + b_ind * erp, 'persist'), 'C1_beta1_compete': (rf + erp, 'compete'),
                 'C2_beta1_persist': (rf + erp, 'persist'),
                 'C3_regression_compete': ((rf + b_reg * erp) if b_reg else None, 'compete')}
        row.update(status='OK', price=price, rf=rf, erp=erp, beta_industry=b_ind, beta_regression=b_reg,
                   book_to_price=(rows[-1]['Common equity'] + portfolio) / shares / price)
        for s, (ke, term) in specs.items():
            v = cell_value(rows, ke, shares, portfolio, term) if ke and ke > 0.025 + 0.005 else None
            row[f'vp_{s}'] = v / price if v is not None and is_number(v) else None
        for y in (1, 3):
            r, m = total_return(prices['adj'], pdate, y), total_return(spy, pdate, y)
            row[f'ret_{y}y'], row[f'spy_{y}y'] = r, m
            row[f'xs_{y}y'] = r - m if r is not None and m is not None else None
        out.append(row)
    return out


def run():
    from intrinsic.sec_data import companyfacts_cached
    if '@' not in os.environ.get('INTRINSIC_SEC_USER_AGENT', ''):
        raise SystemExit('Set INTRINSIC_SEC_USER_AGENT (SEC requires a contact)')
    with open(ERP_FILE) as fh:
        erp_table = json.load(fh)
    spy, tnx = yahoo_history('SPY')['adj'], yahoo_history('^TNX')['close']
    betas = beta_lookup()
    with open(ROWS_CSV, 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction='ignore')
        wr.writeheader()
        uni = universe()
        for i, (cik, ticker, kind, sic) in enumerate(uni, 1):
            try:
                payload = companyfacts_cached(cik, max_age_days=36500)
                rows = value_rows(cik, ticker, kind, sic, payload, yahoo_history(ticker), tnx, spy, erp_table, betas)
            except Exception as exc:                     # never hide: record and continue
                rows = [{'cik': cik, 'ticker': ticker, 'kind': kind, 'status': 'ERROR',
                         'detail': f'{type(exc).__name__}: {exc}'[:160]}]
            for r in rows:
                wr.writerow(r)
            fh.flush()
            if i % 25 == 0:
                print(f'[{i}/{len(uni)}]', flush=True)


# ------------------------------------------------------------------ analysis

def load():
    with open(ROWS_CSV) as fh:
        rows = list(csv.DictReader(fh))
    text = {'cik', 'ticker', 'kind', 'fy_end', 'filed', 'status', 'detail'}
    for r in rows:
        r['cik'] = int(r['cik'])
        for k in FIELDS:
            if k not in text:
                r[k] = float(r[k]) if r.get(k) not in (None, '') else None
    return rows


def summarise(rows):
    key = lambda s: 'book_to_price' if s == 'book_to_price' else f'vp_{s}'
    out = {'n': len(rows), 'companies': len({r['cik'] for r in rows}), 'signals': {}}
    for s in SIGNALS:
        k = key(s)
        vals = [r[k] for r in rows if r.get(k) is not None]
        if not vals:
            continue
        sig = {'n': len(vals)}
        if s != 'book_to_price':
            sig.update(median_value_to_price=median_(vals), share_above_price=sum(v > 1 for v in vals) / len(vals))
        for y in (1, 3):
            sub = [r for r in rows if r.get(k) is not None and r.get(f'xs_{y}y') is not None]
            rho = lambda q, k=k, y=y: spearman([r[k] for r in q], [r[f'xs_{y}y'] for r in q])
            sig[f'spearman_{y}y'] = {'rho': rho(sub), 'ci95': bootstrap_by_company(sub, rho)}
            if s != 'app':
                both = [r for r in sub if r.get('vp_app') is not None]
                diff = lambda q, k=k, y=y: (spearman([r[k] for r in q], [r[f'xs_{y}y'] for r in q])
                                            - spearman([r['vp_app'] for r in q], [r[f'xs_{y}y'] for r in q]))
                sig[f'minus_app_{y}y'] = {'value': diff(both), 'ci95': bootstrap_by_company(both, diff)}
        out['signals'][s] = sig
    return out


def analyse():
    rows = load()
    status = {}
    for r in rows:
        status[r['status']] = status.get(r['status'], 0) + 1
    ok = [r for r in rows if r['status'] == 'OK']
    for r in ok:
        r['lx_3y'] = log_excess(r.get('ret_3y'), r.get('spy_3y'))
    out = {'design': 'validation/results/bank_ke_design.json', 'status_counts': status,
           'pooled': summarise(ok), 'banks': summarise([r for r in ok if r['kind'] == 'bank']),
           'insurers': summarise([r for r in ok if r['kind'] == 'insurer'])}
    out['decision'] = decide(out['pooled'])
    with open(SUMMARY, 'w') as fh:
        json.dump(out, fh, indent=1, default=str)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] != 'analyse':
        run()
    res = analyse()
    print('decision:', res['decision'], '·', res['status_counts'])
    for grp in ('pooled', 'banks', 'insurers'):
        g = res[grp]
        print(f"\n== {grp}: {g['n']} valuations, {g['companies']} companies")
        for s, c in g['signals'].items():
            lvl = (f"median v/p {c['median_value_to_price']:.2f}, above {c['share_above_price']:.0%}"
                   if 'median_value_to_price' in c else 'baseline')
            line = f"  {s:22} n {c['n']:4} {lvl:30}"
            for y in (1, 3):
                sp = c[f'spearman_{y}y']
                line += f" | {y}y {sp['rho']:+.3f} {[round(v, 3) for v in sp['ci95'] or []]}" if sp['rho'] is not None else ''
            d = c.get('minus_app_3y')
            if d:
                line += f" | vs app 3y {d['value']:+.3f} {[round(v, 3) for v in d['ci95'] or []]}"
            if 'R1' in c:
                line += f" | R1 {c['R1']} R2 {c['R2']}"
            print(line)
