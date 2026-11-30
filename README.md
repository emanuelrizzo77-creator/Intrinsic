# Intrinsic

**Automated discounted-cash-flow valuation of US public companies, built from SEC filings and validated out of sample.**

Pick a company and Intrinsic downloads its 10-K financial statements from SEC EDGAR, audits the data, forecasts
ten years of free cash flow to the firm (FCFF) with a single driver-based model, discounts it at a sourced WACC
and shows the intrinsic value per share as a range next to the market price. Every assumption is labelled with
where it comes from and stays editable. The interface is available in **English and Spanish**.

![Intrinsic dashboard — Microsoft overview](docs/figures/overview_en.jpg)

**Live app:** [intrinsic-dcf.streamlit.app](https://intrinsic-dcf.streamlit.app) · **Technical report:** [English (PDF)](docs/Intrinsic_Report_EN.pdf) · [Español (PDF)](docs/Intrinsic_Informe_ES.pdf)
· [read on GitHub](docs/REPORT.md) · [leer en GitHub](docs/INFORME.md)

> Portfolio project by a recent graduate, built to demonstrate financial modelling, data engineering and
> quantitative validation. Research tool, not a professional investment product. Not investment advice.

---

## What makes it different

- **One integrated model, not a model zoo.** Revenue growth, operating margin, capital intensity, working capital
  and tax all follow the same rule: start from the latest year, converge to a long-run anchor at a speed
  estimated from thousands of companies. CapEx and D&A come from a PP&E roll-forward, so they cannot contradict
  each other.
- **Validated before it was trusted.** Fade speeds were estimated on companies with data up to 2018; the design
  and pass/fail criteria were frozen *before* the test; forecasts were then scored on 800 companies the model had
  never seen, for 2019 onward. 5 of 5 criteria passed.
- **Failures are documented, not hidden.** Earlier approaches that lost out of sample (per-metric model
  selection, alternative margin anchors) are kept in `archive/` and summarised below.
- **It refuses rather than guesses.** Missing statements block the valuation instead of being filled with zeros;
  REITs and holding companies are routed to an "outside the scope of this model" page; banks and insurers get
  their own equity-based engine (FCFF does not apply to them).

## How a valuation is built

```
SEC EDGAR (CompanyFacts, submissions)            Yahoo Finance            Damodaran (Jan 2026)
        │                                              │                          │
        ▼                                              ▼                          ▼
 sec_data · sec_tags · sec_history            market_data · market_reference   industry_beta · wacc_inputs
 balance_sheet · operating_capital                    │                          │
        │  audited 10-year history + net-debt bridge   │ price, shares, Treasury  │ betas, ERP, rating spreads
        ▼                                              ▼                          ▼
 inputs.load_inputs ───────────────► forecast.run ◄──────────── wacc_data ─► WACC
                                         │  10-year FCFF, terminal value, equity bridge
                                         ▼
                                 dashboard_panel (Streamlit)
```

### Forecast mechanics (`intrinsic/forecast.py`)

| Driver | Rule | Source of the parameters |
|---|---|---|
| Revenue growth | `g_t = c_t + (g_0 − c)·φ^t`; `c_t = c` for years 1–5, then linear from `c` to `g_T` by year 10 | `g_0` latest year; `c` = median growth of the panel (6.8%), the level `φ` is measured against; `φ` estimated on a panel of 2,578 companies by size bucket |
| Operating margin | `m_t = m* + (m_0 − m*)·ψ^t` | `m*` = median of the company's prior 9 years; `ψ` panel-estimated |
| Loss-making companies | straight line from `m_0` to the **industry** margin in 7 years; value = (1 − p)·going concern + p·net cash | own median implies losses forever; industry margin from Damodaran (Jan 2026); `p` from cash runway (5–50%), editable |
| Fixed assets | `NetPPE_t = k_t · Revenue_t` | company history, panel-estimated convergence |
| Depreciation | `δ · NetPPE_{t−1}` | company depreciation rate |
| CapEx | `ΔNetPPE + depreciation` | follows from the two lines above |
| Working capital | `n_t · Revenue_t` (negative allowed) | company median |
| R&D | capitalised and amortised over an industry life | SIC-based asset life |
| Terminal value | `NOPAT_{H+1} · (1 − g / RONIC)` | reinvestment consistent with terminal growth |

Conservative and optimistic scenarios are the 20th / 80th percentiles of the model's *own measured* forecast
errors, scaled to each company's volatility — not arbitrary ±%.

### Reverse DCF (`intrinsic/reverse_dcf.py`)

Asks what the market price implies instead of what the model thinks. Each mode changes one driver of the selected
scenario and prices it with the same `project` → `value` functions (same terminal value, net-debt bridge and
shares), so at the original driver both engines give the identical price:

| Mode | Solves for | Bounds | Held constant |
|---|---|---|---|
| Growth | premium over the calibrated growth path, full in years 1–5, tapering to 0 by year 10 | −15 to +30 pp/yr | WACC, terminal growth, margins, tax, reinvestment, bridge |
| Margin | long-run operating margin | 0% – 75% | revenue path, WACC, terminal growth, reinvestment rules, bridge |
| WACC | discount rate | g + 0.5 pp – 25% | all cash flows, terminal growth, bridge |

The range is scanned first; Brent's method solves within a single sign change. No solution, several solutions
and non-monotone responses are reported rather than forced; bounds are never widened.

### Discount rate (`intrinsic/wacc_data.py`, `intrinsic/wacc_inputs.py`, `intrinsic/industry_beta.py`)

| Input | Default | Why |
|---|---|---|
| Risk-free rate | live US 10-year Treasury yield | matches the long duration of equity cash flows |
| Equity risk premium | Damodaran implied ERP, 1 Jan 2026 (4.23%) | market-implied, dated |
| Beta | industry unlevered beta (cash-corrected), relevered with the company's D/E | far less noise than one stock's regression beta |
| Cost of debt | risk-free + default spread of a synthetic rating from interest coverage | today's borrowing cost, not old coupons |
| Tax rate | 25% marginal (21% federal + ~4% state) | same rate the forecast converges to |

## Validation

Frozen design: `validation/results/frozen_design.json` · results: `validation/results/final_validation.json`.
Development companies (data ≤ 2018) → 800 fresh NYSE/Nasdaq companies, forecasts from 2019 onward, errors
clustered by company (block bootstrap 95% CIs), figures as originally reported (first vintage).

| Horizon | Revenue error (MAE, log level %) — Intrinsic | Historical median | Random walk |
|---|---:|---:|---:|
| 1 year | **15.8** | 17.6 | 20.3 |
| 3 years | **31.4** | 41.9 | 61.6 |
| 5 years | **37.8** | 57.6 | 86.2 |

| Horizon | Operating-margin error (MAE, pp) — Intrinsic | Historical median | Random walk |
|---|---:|---:|---:|
| 1 year | **8.3** | 11.4 | 8.5 |
| 3 years | **10.9** | 11.6 | 11.7 |
| 5 years | **11.2** | 12.0 | 12.4 |

Revenue bias at 5 years: −5.8% (criterion: |bias| < 10%). All five pre-registered criteria passed.

**What is not validated:** CapEx, D&A and working-capital paths (consistent by construction, not scored as
forecasts), years 6–10 and the terminal value (the panel only supports 5-year tests), and the accuracy of the
final valuation itself.

### Final verdict backtest (`validation/verdict_backtest.py`)

756 point-in-time valuations of 129 held-out companies (10-Ks for fiscal 2012–2020), returns vs SPY. The signal
points the right way but is weak: rank correlation of P(value > price) with excess return +0.05 / +0.08 / +0.03 at
1 / 3 / 5 years (95% intervals include zero); it mostly flags losers (bottom quintile −34% log excess over 3 years)
while Buy signals beat SPY only 49% / 42% / 32% of the time. Survivorship and 2026 betas bias the test; details in
the report, section 7.5.

**Overvaluation flag (replaces the Buy / Hold / Sell headline).** The one pattern found, valuations with a low
P(value > price) trailing the rest, became a single flag (P below 22.5%). Because that cutoff came from the same
data, the rule and its pass criterion were frozen first (`validation/results/verdict_flag_design.json`) and then
tested on fiscal 2021–2022 10-Ks (`python validation/verdict_backtest.py fresh`): flagged valuations trailed the
rest by 13% in mean log return over 3 years, but the 95% interval (−40% to +10%) includes zero, so the result is
**directionally consistent, not confirmed**; at 1 year the gap (−16%) is clear of zero. The dashboard shows this
status next to the flag. Details in the report, section 7.6.

### What was tested and rejected

| Idea | Result |
|---|---|
| Choose the best method per metric from past errors (Adaptive Selector 26D) | Selections were unstable on small samples and did not consistently beat the best single method out of sample. Replaced by one integrated model. |
| Margin anchor = median of 3 or 5 years, industry median, or a 50/50 blend | None beat the 9-year median (`validation/compare_margin_anchors.py`). |
| Move the margin anchor to recent levels when the last 3 years all sit above/below the median | Pre-registered, rejected: errors at 3 and 5 years were higher (`validation/compare_regime_anchor.py`). |

## Coverage beyond the Top 25 (universal engine, beta)

The dashboard is fully tested on the Top 25 list (22 with the FCFF model; JPMorgan and Bank of America
with the bank engine; Berkshire Hathaway with the insurer engine). For any other SEC filer, `validation/universe_coverage.py` draws a
fixed random sample of NYSE/Nasdaq companies (one listing per company) and runs the same steps as the dashboard.
Latest run, 60 non-financial companies (seed 2026):

| Outcome | Companies |
|---|---:|
| **Valued** | **40 (67%)** |
| Refused: development stage (operating losses larger than revenue) | 7 |
| Refused: reported depreciation unusable for the PP&E roll-forward | 6 |
| Refused: no revenue yet / first revenue year | 3 |
| Refused: fewer than 3 years of history | 2 |
| Refused: hyperinflationary reporting currency (IAS 29) | 1 |
| Refused: no operating income tagged | 1 |
| Unexpected errors | **0** |

Loss-making companies with real revenue are valued on an explicit path to their industry's margin, weighted by a
probability of failure; companies losing more than their revenue are still refused. Foreign private issuers (Form
20-F / 40-F, US GAAP or IFRS, any non-hyperinflationary currency) are converted to US GAAP / USD at load time and
valued per traded ADS (11 of the 18 in the sample). Every refusal shows its reason in the dashboard instead of a
number.

**Final verdict.** Each company also gets an overvaluation flag from a Monte Carlo of 1,000 valuations: the flag
is raised when fewer than 22.5% of them exceed the market price, and it is shown with its backtest record (see
above). "No flag" is not a buy signal; the model found no edge in picking winners. The page also shows how the
valuations split around the price ± a margin of safety (15%, editable). It states what the model's numbers say,
not investment advice.

## Limitations

- FCFF covers non-financial companies; banks and insurers use the equity engine (excess return + dividend discount).
  Its ROE forecast passed 2 of 4 out-of-sample criteria (report, section 7.7): never worse than simple benchmarks,
  barely better. Its old defaults (Damodaran regional-bank beta 0.40, excess returns forever) valued 94% of banks
  and insurers above their price; the new defaults (beta 1.0, excess returns end after year 10) passed a frozen test
  on 2021–2022 filings (section 7.8) but rank 1-year returns worse, and insurers alone are inconclusive. REITs and
  holding companies are not valued.
- One SIC code per company, so multi-segment businesses (a retailer with a cloud division) get a single
  industry beta — the dashboard lets you choose another industry.
- The long-run margin anchor is the largest assumption for companies whose economics changed recently; the
  Overview page states it explicitly so it can be challenged.
- Market data comes from Yahoo Finance and can be unavailable or rate-limited.

## Project structure

```
app.py                  Streamlit entry point (inputs and layout)
intrinsic/              valuation engine
  inputs.py             load and audit a company's SEC history and net-debt bridge
  forecast.py           driver model, terminal value, valuation, consistency checks
  reverse_dcf.py        implied growth, margin and WACC that reproduce the market price (same engine)
  value_simulation.py   Monte Carlo of the base valuation for the Final verdict (joint errors, WACC, growth)
  verdict.py, sml.py    overvaluation flag and zone probabilities; Security Market Line and implied return
  sec_data.py           cached SEC EDGAR access, annual facts as originally reported
  sec_history.py        historical statements from XBRL tags
  balance_sheet.py      balance-sheet normalisation
  operating_capital.py  PP&E, working capital, R&D capitalisation
  sec_tags.py           XBRL tag lists and audit
  sector_routing.py     SIC-based routing (FCFF, bank / insurer equity engine, out of scope)
  bank_model.py         equity engine for banks and insurers: excess-return model and dividend discount model
  bank_inputs.py        bank history from SEC (net income to common, book value, payouts)
  insurance_inputs.py   insurer history: operating earnings and book value, equity portfolio at market
  wacc_data.py          market cap, debt, interest coverage, industry beta
  wacc_inputs.py        risk-free rate, ERP, synthetic-rating cost of debt, tax
  industry_beta.py      SIC → Damodaran industry, Hamada relevering
  market_data.py, market_reference.py, sec_client.py, company_directory.py
  dashboard_panel.py    Overview · Forecast · Valuation · Sensitivity · Risk & return · Reverse DCF · Final verdict · Model & Data
  ui/                   design system (theme.py), HTML components and English/Spanish translations (i18n.py)
validation/             calibration, out-of-sample tests and universe coverage (results in validation/results/)
data/                   calibration, Damodaran snapshots, SEC company list
tests/                  unit tests (196), including translation coverage
docs/                   technical report (EN/ES, Markdown and PDF) and figures
archive/                earlier iterations, not used (see archive/README.md)
```

## Run it locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export INTRINSIC_SEC_USER_AGENT="Intrinsic your.name@example.com"   # SEC requires a contact
streamlit run app.py
```

SEC responses are cached in `.intrinsic_cache/` (ignored by git).

```bash
python -m unittest discover -s tests              # unit tests
python -m validation.compare_regime_anchor        # re-run an anchor test from the cached panel
python -m validation.calibrate_fade --n 500       # rebuild the panel and calibration (downloads SEC data)
python -m validation.final_validation             # re-score the frozen design on fresh companies
python -m validation.top25_check                  # data and model readiness for the dashboard universe
python -m validation.top25_baseline check         # engine vs the frozen Top 25 baseline (offline; also a unit test)
python -m validation.universe_coverage            # how much of the SEC universe the dashboard can value
```

## Data sources

- **SEC EDGAR** — XBRL CompanyFacts and submissions (public domain).
- **Yahoo Finance** via `yfinance` — prices, shares outstanding, 10-year Treasury yield.
- **Aswath Damodaran, NYU Stern** — industry betas, implied equity risk premium, synthetic rating spreads
  (January 2026 datasets), stored as dated snapshots in `data/`.
