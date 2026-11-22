"""Final verdict section (shared by the FCFF and bank workspaces). Presentation only; numbers from intrinsic.verdict."""
from __future__ import annotations

import math
from html import escape

import plotly.graph_objects as go
import streamlit as st

from intrinsic import verdict as vd
from intrinsic.ui import components as ui
from intrinsic.ui.i18n import t
from intrinsic.ui.theme import T

# Zones of the value distribution: descriptive, not trading signals (the backtest found no edge on the upper side).
ACTION_LABEL = {'sell': 'Below price', 'hold': 'Within margin', 'buy': 'Above price'}
ACTION_COLOR = {'sell': T['neg'], 'hold': '#6E7A8A', 'buy': T['model']}
ACTION_FILL = {'sell': 'rgba(242,112,123,.28)', 'hold': 'rgba(110,122,138,.28)', 'buy': 'rgba(92,207,191,.22)'}
STATUS = {   # flag_evidence()['status'] -> (tag kind, label)
    'confirmed': ('pos', 'Confirmed on a later period'),
    'directionally_consistent': ('warn', 'Same direction on a later period, not statistically confirmed'),
    'not_supported': ('neg', 'Not supported on a later period'),
    'exploratory': ('plain', 'Exploratory: found and measured on the same data'),
}


def _evidence_html(v, ev, tested):
    """Track-record cell: what the flag (or its absence) has meant in past tests."""
    if not tested:
        return t('The flag was tested on non-financial companies valued with the cash-flow model only. For banks and '
                 'insurers the distribution below describes the model, without a track record.')
    if ev is None:
        return t('No backtest results are available in this deployment.')
    periods = [ev['exploratory']] + ([ev['fresh']] if ev.get('fresh') else [])
    if v['flag']:
        body = t('Median 3-year return against the S&P 500 in past tests, flagged valuations vs the rest:') + ' ' + ' · '.join(
            t('{per}: {a:+.0%} vs {b:+.0%} ({n} flagged)', per=p['period'], a=p['flagged_median_3y'],
              b=p['rest_median_3y'], n=p['n']) for p in periods) + '.'
    else:
        body = t('No flag is not a buy signal: in past tests, valuations the model rated cheapest did not beat the '
                 'S&P 500. The flag only marks prices the model finds hard to justify.')
    kind, label = STATUS[ev['status']]
    detail = ''
    if ev.get('fresh'):
        f = ev['fresh']
        lo, hi = f['ci95'] or (None, None)
        detail = t('Frozen rule re-tested on {n} later valuations ({per}): flagged minus rest {d:+.0%} in mean log return '
                   'over 3 years{ci}.', n=f['n_total'], per=f['period'], d=f['difference'],
                   ci=(t(', 95% interval {lo:+.0%} to {hi:+.0%}', lo=lo, hi=hi) if lo is not None else ''))
    return (f'<div>{body}</div><div class="ix-wrap-tag" style="margin-top:12px">{ui.tag(t(label), kind)}</div>'
            + (f'<div style="font-size:.78rem;line-height:1.5;color:var(--ix-text3);margin-top:8px">{detail}</div>'
               if detail else ''))


def _segmented_bar(probs):
    fig = go.Figure()
    for a in vd.ACTIONS:
        p = probs[a]
        fig.add_trace(go.Bar(
            x=[p * 100], y=[''], orientation='h', name=t(ACTION_LABEL[a]),
            marker=dict(color=ACTION_COLOR[a], line=dict(color=T['bg'], width=2)),
            text=[f'{t(ACTION_LABEL[a])} {p:.0%}' if p >= 0.15 else (f'{p:.0%}' if p >= 0.05 else '')], textposition='inside',
            insidetextanchor='middle', textfont=dict(color=T['bg'], size=13, family="'IBM Plex Mono', monospace"),
            hovertemplate=f'{t(ACTION_LABEL[a])}: {p:.1%}<extra></extra>'))
    fig.update_layout(template='intrinsic', barmode='stack', height=120, hovermode='closest', bargap=0.15,
                      legend=dict(orientation='h', yanchor='bottom', y=1.05, x=0, traceorder='normal'),
                      margin=dict(l=8, r=8, t=36, b=8))
    fig.update_xaxes(range=[0, 100], ticksuffix='%', showgrid=False)
    fig.update_yaxes(showticklabels=False)
    return fig


def _distribution_chart(v, base):
    dist = v['distribution']
    lo = min(vd.quantile(dist, 0.01), v['sell_below'] * 0.9)
    hi = max(vd.quantile(dist, 0.95), v['buy_above'] * 1.2, (base or 0) * 1.2)   # long right tails flatten the curve
    hi = min(hi, max(v['buy_above'], base or 0) * 3)                            # ... and very long ones hide the body
    if dist['kind'] in ('lognormal', 'empirical') and dist.get('log', True):
        lo = max(lo, 0.0)
    n = 240
    xs = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    fig = go.Figure()
    zones = (('sell', lo, v['sell_below']), ('hold', v['sell_below'], v['buy_above']), ('buy', v['buy_above'], hi))
    for a, a0, a1 in zones:
        seg = [x for x in xs if a0 <= x <= a1] or [a0, a1]
        seg = sorted(set([a0] + seg + [a1]))
        fig.add_trace(go.Scatter(x=seg, y=[vd.pdf(dist, x) for x in seg], mode='lines', fill='tozeroy',
                                 fillcolor=ACTION_FILL[a], line=dict(color=ACTION_COLOR[a], width=2),
                                 name=t(ACTION_LABEL[a]), hoverinfo='skip'))
    ymax = max(vd.pdf(dist, x) for x in xs)
    fig.add_vline(x=v['market_price'], line=dict(color=T['market'], width=1.5, dash='dash'))
    fig.add_annotation(x=v['market_price'], y=ymax * 1.08, text=t('Market {p}', p=ui.usd(v['market_price'])),
                       showarrow=False, font=dict(size=11, color=T['text']), yanchor='bottom', bgcolor=T['bg'],
                       borderpad=3)
    if ui.is_num(base):
        fig.add_vline(x=base, line=dict(color=T['model'], width=1.5))
        fig.add_annotation(x=base, y=ymax * 0.92, text=t('Base {p}', p=ui.usd(base)), showarrow=False,
                           font=dict(size=11, color=T['model']), xanchor='left', xshift=4)
    fig.update_layout(template='intrinsic', height=320, hovermode='x', showlegend=False,
                      xaxis_title=t('Intrinsic value per share (USD)'), yaxis_title=t('Likelihood'))
    fig.update_yaxes(showticklabels=False, showgrid=False, range=[0, ymax * 1.25])
    fig.update_xaxes(tickprefix='$')
    return fig


def render_verdict(prices, market_price, reasons, key, chart, simulation=None, flag_tested=True):
    """prices: per-share {'conservative','base','optimistic'}; reasons: [html str]; chart: the _chart card helper;
    simulation: intrinsic.value_simulation.simulate output (Monte Carlo) or None for the scenario-based fit;
    flag_tested: False for engines the flag was never backtested on (banks, insurers)."""
    ui.heading(t('Final verdict'), t("Whether today's price looks stretched against the model, and what that has meant "
                                     'in past tests'))
    sim = simulation if simulation and simulation.get('values') else None
    margin = st.session_state.get(f'verdict_margin_{key}', 15) / 100
    v = (vd.verdict_from_samples(sim['values'], market_price, margin, base=prices.get('base')) if sim else
         vd.verdict(prices, market_price, margin))
    if v is None:
        ui.state_card(t('No verdict'), t('The valuation range is not available for this company, so the model cannot '
                                         'estimate how likely each outcome is.'))
        return
    # The cutoff was measured on Monte Carlo probabilities of the cash-flow model; elsewhere it is not tested.
    tested = flag_tested and sim is not None
    p_above, flagged = v['prob_above_market'], bool(v['flag']) and tested
    if not tested:
        big, tone, tag_kind = t('Not tested'), '', 'plain'
    elif flagged:
        big, tone, tag_kind = t('Overvalued'), 'neg', 'neg'
    else:
        big, tone, tag_kind = t('No flag'), '', 'plain'
    sub = t('{p:.0%} of model valuations exceed the price · flag below {c:.1%}', p=p_above, c=vd.FLAG_CUTOFF)
    ui.md(f'<div class="ix-hero"><div class="ix-hero-top">'
          f'<div class="ix-hero-cell">{ui.tag(t("Overvaluation flag"), tag_kind)}'
          f'<div class="ix-big {tone}">{escape(big)}</div><div class="ix-big-sub">{sub}</div></div>'
          f'<div class="ix-hero-cell" style="grid-column: span 2">{ui.tag(t("Track record"), "plain")}'
          f'<div style="font-size:.9rem;line-height:1.55;color:var(--ix-text2)">'
          f'{_evidence_html(v, vd.flag_evidence(), tested)}</div></div>'
          f'</div></div>')
    st.slider(t('Margin of safety'), min_value=0, max_value=40, value=15, step=5, format='%d%%',
              key=f'verdict_margin_{key}',
              help=t('Width of the middle zone around the market price in the charts below. It does not change the '
                     'flag, which compares value with the price itself.'))
    chart(_segmented_bar(v['probabilities']), 'Share of model valuations in each zone',
          'Conditional on the model\'s assumptions: not the probability that the share price rises or falls',
          key=f'verdict-split-{key}')
    chart(_distribution_chart(v, prices.get('base')), 'Where the probabilities come from',
          ('Monte Carlo distribution of the model value (1,000 valuations), split at the market price ± the margin '
           'of safety') if sim else
          ('Model value distribution from the conservative, base and optimistic scenarios, split at the market price '
           '± the margin of safety'), key=f'verdict-dist-{key}')
    rows = [(t('Model-conditional probability that value exceeds the price'), f"{p_above:.0%}"),
            (t('Upper zone: model value above'), ui.usd(v['buy_above'])),
            (t('Lower zone: model value below'), ui.usd(v['sell_below']))]
    if v.get('price_with_margin'):
        rows.append((t('Price that keeps a {m:.0%} margin of safety on the base value', m=v['margin']),
                     ui.usd(v['price_with_margin'])))
    if sim:
        from intrinsic.value_simulation import percentile_rank
        ranks = {s: percentile_rank(sim['values'], prices.get(s)) for s in ('conservative', 'base', 'optimistic')}
        if all(r is not None for r in ranks.values()):
            rows.append((t('Where the scenarios fall in the simulation'),
                         t('conservative p{c:.0f} · base p{b:.0f} · optimistic p{o:.0f}', c=ranks['conservative'] * 100,
                           b=ranks['base'] * 100, o=ranks['optimistic'] * 100)))
        se = math.sqrt(max(p_above * (1 - p_above), 0.0) / v['n'])
        rows.append((t('Simulation precision'), t('{n:,} valuations · ±{se:.1f} points on the probability',
                                                  n=v['n'], se=se * 100)))
    ui.md('<div class="ix-note"><div class="ix-label">' + t('Why') + '</div><ul>'
          + ''.join(f'<li>{r}</li>' for r in reasons) + '</ul>'
          + '<div class="ix-state" style="margin-top:10px">' + ui.kv_rows(rows) + '</div></div>')
    notes = [t('This is what the model\'s numbers say, not investment advice or a recommendation for your portfolio.')]
    if sim:
        notes.append(t('Each of the 1,000 valuations re-runs the base case with a revenue and margin path drawn from '
                       'errors measured on 610 companies (validated on companies left out of the estimate), a beta '
                       '±{b:.2f}, an equity risk premium ±{e:.1f} points and terminal growth ±{g:.0f} point. The '
                       'revenue and margin errors are measured; the discount-rate and growth spreads are assumptions.',
                       b=sim['inputs']['beta_sd'] or 0, e=(sim['inputs']['erp_sd'] or 0) * 100,
                       g=sim['inputs']['g_half_range'] * 100) if sim['inputs'].get('beta_sd') else
                     t('Each of the 1,000 valuations re-runs the base case with a revenue and margin path drawn from '
                       'errors measured on 610 companies (validated on companies left out of the estimate), a WACC '
                       '±{w:.0f} point (manual discount rate) and terminal growth ±{g:.0f} point. The revenue and margin '
                       'errors are measured; the discount-rate and growth spreads are assumptions.',
                       w=(sim['inputs']['wacc_sd'] or 0) * 100, g=sim['inputs']['g_half_range'] * 100))
    else:
        notes.append(t('The spread comes from the model\'s conservative and optimistic scenarios; uncertainty in the '
                       'discount rate and terminal growth is not included, so real outcomes are wider.'))
    notes.append(t('Backtest biases: only companies still listed today, and 2026 industry betas and spreads. Details in '
                   'the technical report, section 7.5.'))
    if v['one_sided']:
        notes.append(t('One scenario is not valued, so the spread is estimated from the other side and assumed '
                       'symmetric.'))
    st.caption(' '.join(notes))
