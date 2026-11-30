"""Diagnostic (step 1, no decision): why does the bank and insurer engine value most companies far above their price?

  python validation/bank_ke_diagnostic.py        # uses the cached SEC payloads and prices of bank_engine_test.py

Re-values the priced origins of validation/results/bank_engine_rows.csv (fiscal 2012-2020) in a 2 x 2 grid:

  cost of equity     current   rf + Damodaran 2026 industry beta x ERP (regional banks 0.40), as the app does today
                     beta 1    rf + 1.0 x ERP
  after year 10      persist   the app today: ROE stays at its long-run level, so excess returns continue forever
                     compete   excess returns stop after year 10: residual-income terminal value = 0, and the
                               dividend model's stable payout is 1 - g / Ke (growth earns exactly the cost of equity)

and compares each cell's ranking power with a simple baseline, book / price. These 2012-2020 origins have been looked
at, so this is a development sample: the results guide which candidates to freeze, they do not choose one.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from datetime import date

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from validation.bank_engine_test import G, ROWS_CSV, history_as_of, load_rows  # noqa: E402
from validation.verdict_backtest import (  # noqa: E402
    bootstrap_by_company, log_excess, mean, median_, original_10k_filings, spearman)

OUT = os.path.join(_ROOT, 'validation', 'results', 'bank_ke_diagnostic.json')
CELLS = (('current', 'persist'), ('current', 'compete'), ('beta1', 'persist'), ('beta1', 'compete'))
YEARS = (1, 3, 5)


def cell_value(rows, ke, shares, portfolio, terminal):
    """Midpoint value per share (excess-return and dividend-discount) for one cell; None when not valued."""
    from intrinsic import bank_model as bm
    a = bm.derive_assumptions(rows, ke, G, 'base')
    if a['blockers'] or not shares:
        return None
    if terminal == 'compete':
        a['drivers']['stable_payout']['value'] = 1 - G / ke
    ri = bm.excess_return(a, ke, G)
    ddm = bm.dividend_discount(a, ke, G)
    ri_value = ri['equity_value'] - (ri['pv_terminal'] if terminal == 'compete' else 0.0)
    return ((ri_value + portfolio) / shares + (ddm['equity_value'] + portfolio) / shares) / 2


def build():
    from intrinsic.sec_data import companyfacts_cached
    priced = [r for r in load_rows() if r['status'] == 'OK' and r.get('value_mid') is not None]
    by_cik = {}
    for r in priced:
        by_cik.setdefault(r['cik'], []).append(r)
    out = []
    for cik, rs in by_cik.items():
        payload = companyfacts_cached(cik, max_age_days=36500)          # cached by bank_engine_test.py
        filings = original_10k_filings(payload)
        for r in rs:
            e = date.fromisoformat(r['fy_end'])
            rows, _, blockers, _ = history_as_of(payload, filings[e], r['kind'])
            if blockers or not rows:
                continue
            portfolio = (rows[-1].get('Equity portfolio (after tax)') or 0.0) if r['kind'] == 'insurer' else 0.0
            ke = {'current': r['ke'], 'beta1': r['rf'] + r['erp']}
            x = {'cik': cik, 'kind': r['kind'], 'fy_end': r['fy_end'], 'price': r['price'],
                 'book_to_price': (rows[-1]['Common equity'] + portfolio) / r['shares'] / r['price'],
                 'check_current_persist': r['value_mid']}
            for k, t in CELLS:
                v = cell_value(rows, ke[k], r['shares'], portfolio, t)
                x[f'vp_{k}_{t}'] = v / r['price'] if v is not None else None
            for y in YEARS:
                x[f'xs_{y}y'] = r.get(f'xs_{y}y')
                x[f'lx_{y}y'] = log_excess(r.get(f'ret_{y}y'), r.get(f'spy_{y}y'))
            out.append(x)
    return out


def summarise(rows):
    signals = [f'vp_{k}_{t}' for k, t in CELLS] + ['book_to_price']
    res = {'n': len(rows), 'companies': len({r['cik'] for r in rows}), 'cells': {}}
    for s in signals:
        vals = [r[s] for r in rows if r.get(s) is not None]
        cell = {'n': len(vals)}
        if s != 'book_to_price':
            cell.update(median_value_to_price=median_(vals), share_above_price=sum(v > 1 for v in vals) / len(vals),
                        share_within_0_8_to_1_25=sum(0.8 <= v <= 1.25 for v in vals) / len(vals))
        for y in YEARS:
            sub = [r for r in rows if r.get(s) is not None and r.get(f'xs_{y}y') is not None]
            rho = lambda q, s=s, y=y: spearman([r[s] for r in q], [r[f'xs_{y}y'] for r in q])
            cell[f'spearman_{y}y'] = {'rho': rho(sub), 'ci95': bootstrap_by_company(sub, rho, reps=500)}
            if s != 'vp_current_persist':      # paired difference against the app as it is
                both = [r for r in sub if r.get('vp_current_persist') is not None]
                diff = lambda q, s=s, y=y: (spearman([r[s] for r in q], [r[f'xs_{y}y'] for r in q])
                                            - spearman([r['vp_current_persist'] for r in q],
                                                       [r[f'xs_{y}y'] for r in q]))
                cell[f'minus_current_{y}y'] = {'value': diff(both), 'ci95': bootstrap_by_company(both, diff, reps=500)}
        res['cells'][s] = cell
    return res


if __name__ == '__main__':
    rows = build()
    worst = max(abs(r['vp_current_persist'] * r['price'] - r['check_current_persist']) for r in rows)
    out = {'note': 'development sample (fiscal 2012-2020 origins already examined); guides candidates, decides nothing',
           'reproduces_app_values_max_abs_error_per_share': worst,
           'pooled': summarise(rows), 'banks': summarise([r for r in rows if r['kind'] == 'bank']),
           'insurers': summarise([r for r in rows if r['kind'] == 'insurer'])}
    with open(OUT, 'w') as fh:
        json.dump(out, fh, indent=1, default=str)
    print(f"reproduces the app's values to within ${worst:.6f} per share")
    for grp in ('pooled', 'banks', 'insurers'):
        g = out[grp]
        print(f"\n== {grp}: {g['n']} valuations, {g['companies']} companies")
        for s, c in g['cells'].items():
            lvl = (f"median v/p {c['median_value_to_price']:.2f}, above price {c['share_above_price']:.0%}"
                   if 'median_value_to_price' in c else 'baseline')
            sp = c['spearman_3y']
            d = c.get('minus_current_3y')
            print(f"  {s:22} {lvl:38} rank corr 3y {sp['rho']:+.3f} {[round(v, 3) for v in sp['ci95'] or []]}"
                  + (f"  vs app {d['value']:+.3f} {[round(v, 3) for v in d['ci95'] or []]}" if d else ''))
