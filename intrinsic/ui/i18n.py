"""Interface language (English / Spanish). Presentation only.

Usage: t('English text {x}', x=...) returns the text in the language chosen in the sidebar.
The English sentence is the key, so code stays readable and a missing translation falls back to
English instead of failing. Engine diagnostics (driver notes, data-check messages) stay in English.
tests/test_i18n.py checks that every t('...') literal in the UI has a Spanish entry.
"""
from __future__ import annotations

import streamlit as st

LANGUAGES = {'en': 'English', 'es': 'Español'}
STATE_KEY = 'ix_lang'


def lang():
    return st.session_state.get(STATE_KEY, 'en')


def t(text, **kw):
    out = ES.get(text, text) if lang() == 'es' else text
    return out.format(**kw) if kw else out


def scenario(s):
    return t({'conservative': 'Conservative', 'base': 'Base', 'optimistic': 'Optimistic'}[s])


ES = {
    # ---- brand, intro, footer
    'Equity valuation workspace': 'Espacio de valoración de acciones',
    'Equity valuation': 'Valoración de acciones',
    'Language': 'Idioma',
    'INTRINSIC · Data: SEC EDGAR, Yahoo Finance, Damodaran (Jan 2026)':
        'INTRINSIC · Datos: SEC EDGAR, Yahoo Finance, Damodaran (ene 2026)',
    'Student portfolio project — not a professional investment tool or investment advice':
        'Proyecto de portafolio de un estudiante — no es una herramienta profesional ni asesoría de inversión',

    # ---- company selection
    'Company': 'Empresa',
    'Company source': 'Origen de la empresa',
    'Top 25 companies': 'Top 25 empresas',
    'SEC company search': 'Buscador SEC',
    'Selected company': 'Empresa seleccionada',
    'Search name or ticker': 'Buscar nombre o ticker',
    'Search Coca-Cola, KO, etc.': 'Busca Coca-Cola, KO, etc.',
    'SEC directory unavailable: {err}': 'Directorio de la SEC no disponible: {err}',
    'Configure INTRINSIC_SEC_USER_AGENT with a real contact email.':
        'Configura INTRINSIC_SEC_USER_AGENT con un correo de contacto real.',
    'Search any company filed with the SEC in the sidebar to open its workspace. For the fully tested '
    'experience, switch back to <b>Top 25 companies</b>.':
        'Busca en la barra lateral cualquier empresa registrada en la SEC para abrir su espacio de trabajo. '
        'Para la experiencia completamente probada, vuelve a <b>Top 25 empresas</b>.',
    'Universal engine · beta': 'Motor universal · beta',
    'Top 25 · fully tested': 'Top 25 · probado a fondo',

    # ---- beta notice
    'Beta': 'Beta',
    'Universal engine in development': 'Motor universal en desarrollo',
    "You are searching the full SEC universe. Intrinsic's model is fully tested on the <b>25 largest US "
    "companies</b>; extending it to every company that files with the SEC is still in progress. Some companies "
    "will be refused, show incomplete data or need manual inputs while that work continues &mdash; thank you for "
    "your patience. In a random test of 60 non-financial SEC companies, about 2 in 3 can be valued today; the "
    "rest are refused with the reason shown (development-stage companies, missing or unusable data).":
        'Estás buscando en todo el universo de la SEC. El modelo de Intrinsic está probado a fondo con las '
        '<b>25 empresas más grandes de EE. UU.</b>; extenderlo a todas las empresas que reportan a la SEC sigue en '
        'desarrollo. Algunas empresas serán rechazadas, mostrarán datos incompletos o necesitarán datos manuales '
        'mientras avanza ese trabajo &mdash; gracias por tu paciencia. En una prueba aleatoria con 60 empresas no '
        'financieras de la SEC, hoy se pueden valorar aproximadamente 2 de cada 3; las demás se rechazan mostrando '
        'el motivo (empresas en etapa de desarrollo, datos faltantes o inutilizables).',
    'Intrinsic is a portfolio project by a recent graduate, built to demonstrate financial modelling and data '
    'engineering. It is not a professional investment tool, and nothing here is investment advice.':
        'Intrinsic es un proyecto de portafolio de un recién graduado, creado para demostrar modelación financiera '
        'e ingeniería de datos. No es una herramienta profesional de inversión y nada aquí constituye asesoría de '
        'inversión.',

    # ---- header and routing
    'DCF · FCFF, 10-year': 'DCF · FCFF, 10 años',
    'Not valued': 'No valorada',
    'Research tool, not investment advice': 'Herramienta de investigación, no asesoría de inversión',
    'Outside the scope of this model': 'Fuera del alcance de este modelo',
    'Banks earn money on their balance sheet: debt is raw material, not financing, so free cash flow to the firm '
    'and WACC are not meaningful. They need an equity-based model (dividend or excess-return) with regulatory capital.':
        'Los bancos ganan dinero con su balance: la deuda es materia prima, no financiamiento, así que el flujo de '
        'caja libre de la empresa y el WACC no tienen sentido. Necesitan un modelo basado en el patrimonio '
        '(dividendos o retorno en exceso) con capital regulatorio.',
    'Insurers invest premiums before paying claims; cash flow depends on reserves and regulatory capital, which an '
    'FCFF model does not capture.':
        'Las aseguradoras invierten las primas antes de pagar siniestros; su flujo de caja depende de reservas y '
        'capital regulatorio, que un modelo FCFF no captura.',
    'REITs are valued on funds from operations (FFO/AFFO) or net asset value.':
        'Los REIT se valoran por fondos de operaciones (FFO/AFFO) o por valor neto de activos.',
    'Holding and investment companies are valued as the sum of their parts.':
        'Las sociedades de cartera y de inversión se valoran como la suma de sus partes.',
    'Intrinsic values non-financial operating companies with a free-cash-flow-to-the-firm model. Rather than force '
    'a number that would look precise but be wrong, this company is not valued. A sector-specific engine for '
    'financial companies is on the roadmap.':
        'Intrinsic valora empresas operativas no financieras con un modelo de flujo de caja libre de la empresa. En '
        'lugar de forzar un número que parecería preciso pero sería incorrecto, esta empresa no se valora. Un motor '
        'específico para empresas financieras está en la hoja de ruta.',
    'Not enough SEC data to value this company': 'No hay suficientes datos de la SEC para valorar esta empresa',
    'Rather than fill gaps with guesses, Intrinsic does not produce a value. Try another company, or one of the Top 25.':
        'En lugar de llenar los vacíos con suposiciones, Intrinsic no produce un valor. Prueba con otra empresa o '
        'con una del Top 25.',

    # ---- sidebar: assumptions and WACC
    'Assumptions': 'Supuestos',
    'Discount rate (WACC)': 'Tasa de descuento (WACC)',
    'WACC Calculation Mode': 'Modo de cálculo del WACC',
    'Automatic Calculation': 'Cálculo automático',
    'Manual Override': 'Ingreso manual',
    'Automatic WACC uses company-specific market and financial data. Review source dates and assumptions before '
    'relying on the result.':
        'El WACC automático usa datos financieros y de mercado de la empresa. Revisa las fechas de las fuentes y '
        'los supuestos antes de confiar en el resultado.',
    'Loading market and SEC data...': 'Cargando datos de mercado y de la SEC...',
    'Unable to load automatic WACC data: {err}': 'No se pudieron cargar los datos automáticos del WACC: {err}',
    'Check the data sources or switch to Manual Override.':
        'Revisa las fuentes de datos o cambia a ingreso manual.',
    'Market data {market} · SEC debt balance {debt}': 'Datos de mercado {market} · deuda en balance SEC {debt}',
    'Risk-free rate (%)': 'Tasa libre de riesgo (%)',
    'Stock regression (Blume-adjusted)': 'Regresión de la acción (ajuste de Blume)',
    'Yahoo regression beta {raw:.2f}, Blume-adjusted {blume:.2f}':
        'beta de regresión de Yahoo {raw:.2f}, ajustada por Blume {blume:.2f}',
    'Yahoo Finance has no regression beta for this stock': 'Yahoo Finance no tiene beta de regresión para esta acción',
    'Beta basis (industry)': 'Base de la beta (industria)',
    'Matched automatically from SEC SIC {sic} ({match} match). ':
        'Asignada automáticamente desde el SIC {sic} de la SEC (coincidencia {match}). ',
    'No industry match ({reason}). ': 'Sin industria asignada ({reason}). ',
    "Change it when the company's main risk sits in another business (one SIC code cannot describe a "
    "multi-segment company).":
        'Cámbiala cuando el riesgo principal de la empresa esté en otro negocio (un solo código SIC no describe a '
        'una empresa con varios segmentos).',
    "Industry (bottom-up) beta: {industry} unlevered beta {bu:.2f} (cash-corrected, {n} US firms; Damodaran, Jan "
    "2026), relevered with this company's debt / market equity of {de:.0%} at a {tax:.0%} marginal tax rate. For "
    "comparison: {regression}. Industry averages are far less noisy than one stock's regression. Type another "
    "value to override.":
        'Beta de industria (bottom-up): {industry}, beta desapalancada {bu:.2f} (corregida por caja, {n} empresas de '
        'EE. UU.; Damodaran, ene 2026), reapalancada con la deuda / capitalización de esta empresa de {de:.0%} y una '
        'tasa impositiva marginal de {tax:.0%}. Como comparación: {regression}. Los promedios de industria tienen '
        'mucho menos ruido que la regresión de una sola acción. Escribe otro valor para reemplazarla.',
    'Yahoo regression beta {raw:.2f} with the Blume adjustment (0.67 × raw + 0.33). Single-stock betas are noisy. '
    'Type another value to override.':
        'Beta de regresión de Yahoo {raw:.2f} con el ajuste de Blume (0,67 × original + 0,33). Las betas de una sola '
        'acción tienen mucho ruido. Escribe otro valor para reemplazarla.',
    'Beta (levered)': 'Beta (apalancada)',
    'broad SIC match, check the industry': 'coincidencia SIC amplia, revisa la industria',
    'only {n} firms in industry': 'solo {n} empresas en la industria',
    'Beta source: industry · {detail}': 'Fuente de la beta: industria · {detail}',
    'Beta source: stock regression (Blume)': 'Fuente de la beta: regresión de la acción (Blume)',
    'Equity risk premium (%)': 'Prima de riesgo de mercado (%)',
    'The premium investors demand over Treasuries for the US market as a whole.':
        'La prima que exigen los inversionistas sobre los bonos del Tesoro para el mercado de EE. UU. en conjunto.',
    'Assumption: risk-free + 1.11% (BBB default spread, Damodaran Jan 2026) because SEC filings do not tag interest '
    'expense for this company. Edit if you know its rating.':
        'Supuesto: tasa libre de riesgo + 1,11% (spread de una calificación BBB, Damodaran ene 2026), porque los '
        'reportes de la SEC no etiquetan el gasto por intereses de esta empresa. Edítalo si conoces su calificación.',
    '. For comparison, historical interest / average debt was {kd:.2%} (FY {fy}), which reflects older coupons '
    "rather than today's borrowing cost.":
        '. Como comparación, el interés histórico / deuda promedio fue {kd:.2%} (año fiscal {fy}), que refleja '
        'cupones antiguos y no el costo actual de endeudarse.',
    'Pre-tax cost of debt (%)': 'Costo de la deuda antes de impuestos (%)',
    'Cost of debt: synthetic rating from interest coverage': 'Costo de la deuda: calificación sintética por cobertura de intereses',
    'Cost of debt: assumed BBB spread · interest coverage unavailable':
        'Costo de la deuda: spread BBB supuesto · cobertura de intereses no disponible',
    'Marginal tax rate (%)': 'Tasa impositiva marginal (%)',
    'Used for the debt tax shield; matches the long-run tax rate in the forecast.':
        'Se usa para el escudo fiscal de la deuda; coincide con la tasa impositiva de largo plazo de la proyección.',
    'Market capitalization': 'Capitalización de mercado',
    'Total debt': 'Deuda total',
    'Cost of equity': 'Costo del patrimonio',
    'WACC': 'WACC',
    'Every input shows its source under the ? icon and stays editable. Defaults: live 10-year Treasury, Damodaran '
    'implied ERP and industry beta, synthetic-rating cost of debt, 25% marginal tax.':
        'Cada dato muestra su fuente en el ícono ? y se puede editar. Valores por defecto: bono del Tesoro a 10 años '
        'del día, prima implícita y beta de industria de Damodaran, costo de la deuda por calificación sintética y '
        'tasa marginal de 25%.',
    'Manual WACC (%)': 'WACC manual (%)',
    'Terminal growth (%)': 'Crecimiento terminal (%)',

    # ---- sidebar: market reference
    'Market price & shares': 'Precio de mercado y acciones',
    'Market Data Mode': 'Modo de datos de mercado',
    'Automatic': 'Automático',
    'Loading market reference...': 'Cargando referencia de mercado...',
    'Market reference unavailable: {err}': 'Referencia de mercado no disponible: {err}',
    'Market data unavailable. Retry or use manual inputs after restoring the data source.':
        'Datos de mercado no disponibles. Reintenta o usa datos manuales.',
    'Market price': 'Precio de mercado',
    'Shares outstanding': 'Acciones en circulación',
    'Yahoo Finance · retrieved {ts} UTC': 'Yahoo Finance · obtenido {ts} UTC',
    'Market Price (USD)': 'Precio de mercado (USD)',
    'Shares Outstanding (shares)': 'Acciones en circulación (acciones)',
    'Manual values are illustrative until verified.': 'Los valores manuales son ilustrativos hasta verificarlos.',
    'Fallback share count from SEC common stock is not necessarily diluted; market price default $100 is a '
    'placeholder. Enter verified figures.':
        'El número de acciones de respaldo de la SEC no necesariamente está diluido; el precio de $100 por defecto es '
        'un marcador. Ingresa cifras verificadas.',
    'WACC must be greater than Terminal Growth.': 'El WACC debe ser mayor que el crecimiento terminal.',
    'Discount rate': 'Tasa de descuento',
    'Terminal growth': 'Crecimiento terminal',
    'Manual': 'Manual',
    'Auto': 'Auto',
    'Edited': 'Editado',
    'Default': 'Por defecto',
    'Manual input': 'Dato manual',
    'Yahoo Finance · {ts} UTC': 'Yahoo Finance · {ts} UTC',

    # ---- forecast assumptions (sidebar)
    'Forecast assumptions': 'Supuestos de proyección',
    "Pre-filled with the model's values." ' Change any number to run your own case; changed inputs are labelled '
    '"Your input".':
        'Precargados con los valores del modelo. Cambia cualquier número para correr tu propio caso; los datos '
        'cambiados se marcan como "Tu dato".',
    # ---- verdict audit (November 2026)
    'Monte Carlo distribution of the model value (1,000 valuations), split at the market price ± the margin of safety':
        'Distribución Monte Carlo del valor del modelo (1.000 valoraciones), dividida en el precio de mercado ± el margen de seguridad',
    'Where the scenarios fall in the simulation':
        'Dónde caen los escenarios en la simulación',
    'conservative p{c:.0f} · base p{b:.0f} · optimistic p{o:.0f}':
        'conservador p{c:.0f} · base p{b:.0f} · optimista p{o:.0f}',
    'Simulation precision':
        'Precisión de la simulación',
    '{n:,} valuations · ±{se:.1f} points on the verdict share':
        '{n:,} valoraciones · ±{se:.1f} puntos en la proporción del veredicto',
    'Each of the 1,000 valuations re-runs the base case with a revenue and margin path drawn from errors measured on 610 companies (validated on companies left out of the estimate), a beta ±{b:.2f}, an equity risk premium ±{e:.1f} points and terminal growth ±{g:.0f} point. The revenue and margin errors are measured; the discount-rate and growth spreads are assumptions.':
        'Cada una de las 1.000 valoraciones repite el caso base con una trayectoria de ingresos y margen tomada de errores medidos en 610 empresas (validados con empresas que quedaron fuera de la estimación), una beta ±{b:.2f}, una prima de riesgo ±{e:.1f} puntos y un crecimiento terminal ±{g:.0f} punto. Los errores de ingresos y margen están medidos; las dispersiones de la tasa de descuento y del crecimiento son supuestos.',
    'Each of the 1,000 valuations re-runs the base case with a revenue and margin path drawn from errors measured on 610 companies (validated on companies left out of the estimate), a WACC ±{w:.0f} point (manual discount rate) and terminal growth ±{g:.0f} point. The revenue and margin errors are measured; the discount-rate and growth spreads are assumptions.':
        'Cada una de las 1.000 valoraciones repite el caso base con una trayectoria de ingresos y margen tomada de errores medidos en 610 empresas (validados con empresas que quedaron fuera de la estimación), un WACC ±{w:.0f} punto (tasa de descuento manual) y un crecimiento terminal ±{g:.0f} punto. Los errores de ingresos y margen están medidos; las dispersiones de la tasa de descuento y del crecimiento son supuestos.',
    'Probabilities are conditional on the model. In a backtest of 756 past valuations of 129 companies (2012-2020), higher probabilities ranked later returns only weakly, Buy signals did not beat the S&P 500 and the clearest signal was at the low end: the lowest probabilities underperformed. The buy and sell zones are thresholds on the model value (market price ± the margin), not prices to trade at.':
        'Las probabilidades están condicionadas al modelo. En un backtest de 756 valoraciones pasadas de 129 empresas (2012-2020), las probabilidades más altas ordenaron los rendimientos posteriores solo débilmente, las señales de Comprar no superaron al S&P 500 y la señal más clara estuvo en el extremo bajo: las probabilidades más bajas rindieron peor. Las zonas de compra y venta son umbrales sobre el valor del modelo (precio de mercado ± el margen), no precios a los que operar.',
    'Excess return vs CAPM': 'Exceso de rendimiento frente a CAPM',
    'implied − required (cost of equity)':
        'implícito − requerido (costo del patrimonio)',
    'Share of model outcomes in each zone':
        'Parte de los resultados del modelo en cada zona',
    "Conditional on the model's assumptions: not the probability that the share price rises or falls":
        'Condicionado a los supuestos del modelo: no es la probabilidad de que el precio de la acción suba o baje',
    'Buy zone: model value above':
        'Zona de compra: valor del modelo por encima de',
    'Sell zone: model value below':
        'Zona de venta: valor del modelo por debajo de',
    'Model-conditional probability that value exceeds the price':
        'Probabilidad, condicionada al modelo, de que el valor supere el precio',
    'Price that keeps a {m:.0%} margin of safety on the base value':
        'Precio que conserva un margen de seguridad de {m:.0%} sobre el valor base',
    "Probabilities are conditional on the model's assumptions: base is the median and the conservative and optimistic cases are placed at the 20th and 80th percentiles. They are not calibrated against realised returns. The buy and sell zones are thresholds on the model value (market price ± the margin), not prices to trade at.":
        'Las probabilidades están condicionadas a los supuestos del modelo: el caso base es la mediana y el conservador y el optimista se ubican en los percentiles 20 y 80. No están calibradas con rendimientos realizados. Las zonas de compra y venta son umbrales sobre el valor del modelo (precio de mercado ± el margen), no precios a los que operar.',
    # ---- reverse DCF
    '{pp:+.1f} pp a year in years 1–5, tapering to 0 by year {n}: {n}-year CAGR {c:.1%}':
        '{pp:+.1f} pp al año en los años 1–5, bajando a 0 en el año {n}: CAGR a {n} años de {c:.1%}',
    '{n}-year CAGR {c:.1%} (year 1: {g1:.1%})':
        'CAGR a {n} años de {c:.1%} (año 1: {g1:.1%})',
    "<strong>Growth:</strong> to justify {p}, {name} would need revenue growth {pp:.1f} points a year {dir} Intrinsic's forecast in years 1–5 ({n}-year CAGR of {ic:.1%} instead of {c:.1%}), with WACC, margins and reinvestment unchanged.":
        '<strong>Crecimiento:</strong> para justificar {p}, {name} necesitaría un crecimiento de ingresos {pp:.1f} puntos al año {dir} del pronóstico de Intrinsic en los años 1–5 (CAGR a {n} años de {ic:.1%} en lugar de {c:.1%}), con el WACC, los márgenes y la reinversión sin cambios.',
    '**{n}-Year Compound Annual Growth Rate (CAGR):** the constant annual growth rate equivalent to the projected revenue path over the {n} years. It does not mean the company grows at exactly that rate every year.':
        '**Crecimiento anual compuesto (CAGR) a {n} años:** representa la tasa de crecimiento anual constante equivalente a la trayectoria proyectada de ingresos durante los {n} años. No significa que la empresa crezca exactamente a esa tasa cada año.',
    '{mT:.1%} target · {mH:.1%} in year {n}': '{mT:.1%} objetivo · {mH:.1%} en el año {n}',
    'Intrinsic value': 'Valor intrínseco',
    "<strong>Discount rate:</strong> with Intrinsic's cash flows, the price corresponds to a WACC of {x:.2%} instead of {w:.2%}. This is a diagnostic of the expectations in the price, not the company's true cost of capital.":
        '<strong>Tasa de descuento:</strong> con los flujos de caja de Intrinsic, el precio corresponde a un WACC de {x:.2%} en lugar de {w:.2%}. Es un diagnóstico de las expectativas que hay en el precio, no el verdadero costo de capital de la empresa.',
    '<strong>Discount rate:</strong> {why}.':
        '<strong>Tasa de descuento:</strong> {why}.',
    '<strong>Growth:</strong> {why}: within a premium of {lo:+.0f} to {hi:+.0f} points a year, growth alone cannot reproduce {p} with the other assumptions unchanged.':
        '<strong>Crecimiento:</strong> {why}: con una prima entre {lo:+.0f} y {hi:+.0f} puntos al año, el crecimiento por sí solo no reproduce {p} con los demás supuestos sin cambios.',
    "<strong>Margin:</strong> with Intrinsic's revenue path, the price requires a long-run operating margin of {x:.1%}, against {m:.1%} assumed and {m0:.1%} in the latest year.":
        '<strong>Margen:</strong> con la trayectoria de ingresos de Intrinsic, el precio requiere un margen operativo de largo plazo de {x:.1%}, frente al {m:.1%} supuesto y al {m0:.1%} del último año.',
    "<strong>Margin:</strong> {why}: no long-run margin between {lo:.0%} and {hi:.0%} reproduces {p} with Intrinsic's revenue path.":
        '<strong>Margen:</strong> {why}: ningún margen de largo plazo entre {lo:.0%} y {hi:.0%} reproduce {p} con la trayectoria de ingresos de Intrinsic.',
    'Did not converge':
        'No convergió',
    'Each requirement is solved on its own by searching for the value at which the DCF price equals the market price, inside fixed economic bounds that are never widened. These are the expectations embedded in the price, not forecasts, and a gap between price and value is not by itself a buy or sell signal.':
        'Cada requisito se resuelve por separado buscando el valor con el que el precio DCF iguala al precio de mercado, dentro de límites económicos fijos que nunca se amplían. Son las expectativas incorporadas en el precio, no pronósticos, y una diferencia entre precio y valor no es por sí sola una señal de compra o venta.',
    "Each row is solved on its own, holding everything else at Intrinsic's values":
        'Cada fila se resuelve por separado, manteniendo todo lo demás en los valores de Intrinsic',
    'Historical (latest year)':
        'Histórico (último año)',
    'Historical median':
        'Mediana histórica',
    'Implied assumptions':
        'Supuestos implícitos',
    'Implied by the market price':
        'Implícito en el precio de mercado',
    'Intrinsic ({scen})':
        'Intrinsic ({scen})',
    'Intrinsic assumption':
        'Supuesto de Intrinsic',
    'Intrinsic forecast vs the path the market price requires (growth premium mode)':
        'Pronóstico de Intrinsic frente a la trayectoria que requiere el precio de mercado (modo prima de crecimiento)',
    'Intrinsic long-run target':
        'Objetivo de largo plazo de Intrinsic',
    'Intrinsic, final forecast year':
        'Intrinsic, último año del pronóstico',
    'Invalid inputs':
        'Datos inválidos',
    'It needs a market price and a DCF value for this scenario.':
        'Necesita un precio de mercado y un valor DCF para este escenario.',
    'Market-implied':
        'Implícito del mercado',
    'Market-implied requirement':
        'Requerimiento implícito del mercado',
    'No market-implied growth path: {why}':
        'Sin trayectoria de crecimiento implícita: {why}',
    'No model value in the range':
        'El modelo no da valor en el rango',
    'No solution within the bounds':
        'Sin solución dentro de los límites',
    'Operating margin':
        'Margen operativo',
    'Operating margin (long run)':
        'Margen operativo (largo plazo)',
    'Price minus value':
        'Precio menos valor',
    'Reverse DCF not available':
        'DCF inverso no disponible',
    'Reverse DCF — Market expectations':
        'DCF inverso — Expectativas del mercado',
    'Reverse DCF':
        'DCF inverso',
    'Several solutions; none selected':
        'Varias soluciones; no se elige ninguna',
    'Solved':
        'Resuelto',
    'Solver':
        'Solucionador',
    'Status':
        'Estado',
    'Variable':
        'Variable',
    "What the company would have to deliver for today's price to be fair, using the same cash-flow engine":
        'Lo que la empresa tendría que lograr para que el precio de hoy sea justo, con el mismo motor de flujos de caja',
    'above':
        'por encima',
    'below':
        'por debajo',
    'converged in {i} iterations · residual {r} per share':
        'convergió en {i} iteraciones · residuo {r} por acción',
    'held constant in every mode':
        'constante en todos los modos',
    'used by Intrinsic':
        'usado por Intrinsic',
    '{p:+.1%} of the intrinsic value':
        '{p:+.1%} del valor intrínseco',
    '{scen} scenario':
        'escenario {scen}',
    '{why} (premium tested from {lo:+.0f} to {hi:+.0f} pp a year)':
        '{why} (prima probada de {lo:+.0f} a {hi:+.0f} pp al año)',
    '{why} (tested {lo:.0%} to {hi:.0%})':
        '{why} (probado de {lo:.0%} a {hi:.0%})',
    'Revenue growth: Intrinsic vs market-implied':
        'Crecimiento de ingresos: Intrinsic vs implícito del mercado',
    'Revenue: Intrinsic vs market-implied':
        'Ingresos: Intrinsic vs implícito del mercado',
    'The value does not move in one direction across the range; check the solution.':
        'El valor no se mueve en una sola dirección en el rango; revisa la solución.',
    'Requires {pp:.1f} extra points of revenue growth a year for five years: far above the persistence observed for companies of this size.':
        'Requiere {pp:.1f} puntos extra de crecimiento de ingresos al año durante cinco años: muy por encima de la persistencia observada en empresas de este tamaño.',
    'Requires a long-run margin of {x:.1%}, more than 5 points above the latest {m0:.1%}.':
        'Requiere un margen de largo plazo de {x:.1%}, más de 5 puntos por encima del último {m0:.1%}.',
    'Implied WACC {x:.2%} is below the risk-free rate ({rf:.2%}): no investor would accept a risky stock at that return, so the price embeds growth or margins above the forecast.':
        'El WACC implícito de {x:.2%} está por debajo de la tasa libre de riesgo ({rf:.2%}): ningún inversor aceptaría ese rendimiento por una acción con riesgo, así que el precio incorpora crecimiento o márgenes superiores al pronóstico.',
    'Implied WACC is within 1 point of terminal growth: the value is extremely sensitive here.':
        'El WACC implícito está a menos de 1 punto del crecimiento terminal: el valor es extremadamente sensible en esta zona.',
    'Reset to model values': 'Volver a los valores del modelo',
    'Revenue growth next year (%)': 'Crecimiento de ingresos el próximo año (%)',
    'Model estimate for next year. The excess over typical company growth then fades at the calibrated speed, and '
    'growth reaches the terminal rate by year 10.':
        'Estimación del modelo para el próximo año. Luego el exceso sobre el crecimiento típico de una empresa se '
        'disipa a la velocidad calibrada, y el crecimiento llega a la tasa terminal en el año 10.',
    'Long-run operating margin (%)': 'Margen operativo de largo plazo (%)',
    "Operating margin before amortisation of acquired intangibles that the business converges to. Default: median "
    "of the company's prior 9 years.":
        'Margen operativo, antes de la amortización de intangibles adquiridos, al que converge el negocio. Por '
        'defecto: mediana de los 9 años anteriores de la empresa.',
    'Fixed assets per $ of revenue (%)': 'Activos fijos por cada $ de ingresos (%)',
    'Net PP&E / revenue in the long run. Higher = more capital-intensive = more CapEx to grow.':
        'Activo fijo neto / ingresos en el largo plazo. Más alto = más intensivo en capital = más CapEx para crecer.',
    'Working capital % of revenue (%)': 'Capital de trabajo como % de ingresos (%)',
    'Operating working capital / revenue. Negative values mean suppliers/customers finance growth.':
        'Capital de trabajo operativo / ingresos. Los valores negativos significan que proveedores o clientes '
        'financian el crecimiento.',
    'Long-run tax rate (%)': 'Tasa impositiva de largo plazo (%)',
    'Tax rate the company converges to by year 10 (US statutory 21% + ~4% state by default).':
        'Tasa impositiva a la que converge la empresa al año 10 (21% federal de EE. UU. + ~4% estatal por defecto).',

    # ---- workspace controls and states
    'Loading SEC financial statements...': 'Cargando estados financieros de la SEC...',
    'SEC financial data unavailable for {ticker}: {err}': 'Datos financieros de la SEC no disponibles para {ticker}: {err}',
    'Not valued with FCFF: {category} — {reason}': 'No valorada con FCFF: {category} — {reason}',
    'Valuation blocked: the debt, cash or share count could not be verified from SEC filings.':
        'Valoración bloqueada: no se pudo verificar la deuda, la caja o el número de acciones en los reportes de la SEC.',
    'Valuation blocked — required SEC data is missing:': 'Valoración bloqueada — faltan datos requeridos de la SEC:',
    'Dashboard section': 'Sección del dashboard',
    'Overview': 'Resumen',
    'Forecast': 'Proyección',
    'Valuation': 'Valoración',
    'Sensitivity': 'Sensibilidad',
    'Model & Data': 'Modelo y datos',
    'Risk & return': 'Riesgo y rendimiento',
    # ---- readable driver names (Model & Data) and other November 2026 labels
    'Revenue, latest year': 'Ingresos, último año',
    'Latest fiscal year': 'Último año fiscal',
    'Revenue growth, latest year': 'Crecimiento de ingresos, último año',
    'Panel median growth (anchor)': 'Crecimiento mediano del panel (ancla)',
    'Share of excess growth kept each year': 'Parte del crecimiento en exceso que se mantiene cada año',
    'Share of the margin gap kept each year': 'Parte de la brecha de margen que se mantiene cada año',
    'Share of the capital-intensity gap kept each year':
        'Parte de la brecha de intensidad de capital que se mantiene cada año',
    'Operating margin, latest year': 'Margen operativo, último año',
    'Operating margin, long run': 'Margen operativo, largo plazo',
    'Tax rate, latest year': 'Tasa de impuestos, último año',
    'Tax rate, long run': 'Tasa de impuestos, largo plazo',
    'Net PP&E, latest': 'PP&E neto, último',
    'Net PP&E / revenue, latest': 'PP&E neto / ingresos, último',
    'Net PP&E / revenue, long run': 'PP&E neto / ingresos, largo plazo',
    'Depreciation rate': 'Tasa de depreciación',
    'Acquired-intangible amortisation, latest': 'Amortización de intangibles adquiridos, último',
    'Operating working capital, latest': 'Capital de trabajo operativo, último',
    'Working capital / revenue, latest': 'Capital de trabajo / ingresos, último',
    'Working capital / revenue, long run': 'Capital de trabajo / ingresos, largo plazo',
    'R&D amortisation life': 'Vida de amortización de I+D',
    'R&D spend, oldest to latest': 'Gasto en I+D, del más antiguo al último',
    'Capitalised R&D asset, latest': 'Activo de I+D capitalizado, último',
    'R&D / revenue, latest': 'I+D / ingresos, último',
    'R&D / revenue, long run': 'I+D / ingresos, largo plazo',
    'PP&E growth not explained by CapEx': 'Crecimiento de PP&E no explicado por el CapEx',
    'Return on new capital after year 10': 'Retorno sobre capital nuevo después del año 10',
    'Steady state (advantages persist)': 'Estado estable (las ventajas persisten)',
    'Equal to WACC (no excess returns)': 'Igual al WACC (sin retornos en exceso)',
    'Years to reach the industry margin': 'Años para alcanzar el margen de la industria',
    'Revenue error band, years 1-5': 'Banda de error de ingresos, años 1-5',
    'Margin error band, years 1-5': 'Banda de error de margen, años 1-5',
    '{n:g} years': '{n:g} años',
    'Not solved': 'Sin solución',
    'vs price': 'vs precio',
    'Colour = value vs the market price (${mp:,.2f}): green above, red below, darker further away. Outlined cell = '
    'current inputs. N/A = WACC not above growth, or no positive terminal profit.':
        'Color = valor frente al precio de mercado (${mp:,.2f}): verde por encima, rojo por debajo, más oscuro cuanto '
        'más lejos. Celda resaltada = datos actuales. N/A = WACC no mayor que el crecimiento, o sin utilidad terminal '
        'positiva.',
    'Colour = value vs the market price (${mp:,.2f}): green above, red below, darker further away. Outlined cell = '
    'current inputs. N/A = cost of equity not above growth, or long-run ROE not above growth.':
        'Color = valor frente al precio de mercado (${mp:,.2f}): verde por encima, rojo por debajo, más oscuro cuanto '
        'más lejos. Celda resaltada = datos actuales. N/A = costo del patrimonio no mayor que el crecimiento, o ROE de '
        'largo plazo no mayor que el crecimiento.',
    'Tap » at the top left to change company or edit assumptions.':
        'Toca » arriba a la izquierda para cambiar de empresa o editar los supuestos.',
    'Yahoo Finance is not responding, so the last price retrieved ({ts} UTC) is used. Values may be out of date.':
        'Yahoo Finance no responde, así que se usa el último precio obtenido ({ts} UTC). Los valores pueden estar '
        'desactualizados.',
    'Market (1.0, tested default)': 'Mercado (1,0, valor por defecto probado)',
    'Average risk of the stock market. In a test on 2021-2022 filings of 142 listed banks and insurers, this default '
    '(with excess returns ending after year 10) ranked later returns better than the industry betas, which valued 94% '
    'of them above their price.':
        'Riesgo promedio del mercado accionario. En una prueba con los informes 2021-2022 de 142 bancos y aseguradoras '
        'cotizados, este valor por defecto (con retornos en exceso que terminan después del año 10) ordenó mejor los '
        'rendimientos posteriores que las betas de industria, que valoraban al 94% por encima de su precio.',
    'The company is expected to earn <b>{s} above</b> its cost of equity over the next 10 years, so it is worth more '
    'than its book value. After year 10 the model assumes competition removes that advantage.':
        'Se espera que la empresa gane <b>{s} por encima</b> de su costo del patrimonio durante los próximos 10 años, así '
        'que vale más que su valor contable. Después del año 10 el modelo supone que la competencia elimina esa ventaja.',
    # ---- overvaluation flag (November 2026)
    "Whether today's price looks stretched against the model, and what that has meant in past tests":
        'Si el precio de hoy luce exigente frente al modelo, y qué ha significado eso en pruebas pasadas',
    'Overvaluation flag': 'Alerta de sobrevaloración',
    'Overvalued': 'Sobrevalorada',
    'No flag': 'Sin alerta',
    'Not tested': 'No probada',
    'Track record': 'Historial',
    '{p:.0%} of model valuations exceed the price · flag below {c:.1%}':
        '{p:.0%} de las valoraciones del modelo superan el precio · alerta por debajo de {c:.1%}',
    'Median 3-year return against the S&P 500 in past tests, flagged valuations vs the rest:':
        'Rendimiento mediano a 3 años frente al S&P 500 en pruebas pasadas, valoraciones con alerta vs el resto:',
    '{per}: {a:+.0%} vs {b:+.0%} ({n} flagged)': '{per}: {a:+.0%} vs {b:+.0%} ({n} con alerta)',
    'No flag is not a buy signal: in past tests, valuations the model rated cheapest did not beat the S&P 500. The flag '
    'only marks prices the model finds hard to justify.':
        'Sin alerta no es una señal de compra: en pruebas pasadas, las valoraciones que el modelo veía más baratas no '
        'superaron al S&P 500. La alerta solo marca precios que el modelo encuentra difíciles de justificar.',
    'The flag was tested on non-financial companies valued with the cash-flow model only. For banks and insurers the '
    'distribution below describes the model, without a track record.':
        'La alerta solo se probó en empresas no financieras valoradas con el modelo de flujos de caja. Para bancos y '
        'aseguradoras, la distribución de abajo describe el modelo, sin historial.',
    'No backtest results are available in this deployment.':
        'No hay resultados de backtest disponibles en esta instalación.',
    'Confirmed on a later period': 'Confirmada en un periodo posterior',
    'Same direction on a later period, not statistically confirmed':
        'Misma dirección en un periodo posterior, sin confirmación estadística',
    'Not supported on a later period': 'No respaldada en un periodo posterior',
    'Exploratory: found and measured on the same data': 'Exploratoria: hallada y medida con los mismos datos',
    'Frozen rule re-tested on {n} later valuations ({per}): flagged minus rest {d:+.0%} in mean log return over 3 '
    'years{ci}.':
        'Regla congelada y probada de nuevo en {n} valoraciones posteriores ({per}): con alerta menos el resto '
        '{d:+.0%} en rendimiento logarítmico medio a 3 años{ci}.',
    ', 95% interval {lo:+.0%} to {hi:+.0%}': ', intervalo de 95% de {lo:+.0%} a {hi:+.0%}',
    'Width of the middle zone around the market price in the charts below. It does not change the flag, which compares '
    'value with the price itself.':
        'Ancho de la zona central alrededor del precio de mercado en los gráficos de abajo. No cambia la alerta, que '
        'compara el valor con el precio mismo.',
    'Share of model valuations in each zone': 'Parte de las valoraciones del modelo en cada zona',
    'Below price': 'Bajo el precio',
    'Within margin': 'Dentro del margen',
    'Above price': 'Sobre el precio',
    'Upper zone: model value above': 'Zona superior: valor del modelo mayor que',
    'Lower zone: model value below': 'Zona inferior: valor del modelo menor que',
    '{n:,} valuations · ±{se:.1f} points on the probability': '{n:,} valoraciones · ±{se:.1f} puntos en la probabilidad',
    'Backtest biases: only companies still listed today, and 2026 industry betas and spreads. Details in the technical '
    'report, section 7.5.':
        'Sesgos del backtest: solo empresas que cotizan hoy, y betas y diferenciales de industria de 2026. Detalles en el '
        'informe técnico, sección 7.5.',
    # ---- final verdict
    'Final verdict': 'Veredicto final',
    "What the model's numbers say about buying, holding or selling at today's price":
        'Lo que dicen los números del modelo sobre comprar, mantener o vender al precio de hoy',
    'Margin of safety': 'Margen de seguridad',
    'How far value and price must differ before the model says buy or sell. A wider margin makes Hold more likely.':
        'Cuánto deben diferir el valor y el precio antes de que el modelo diga comprar o vender. Un margen más amplio '
        'hace más probable Mantener.',
    'No verdict': 'Sin veredicto',
    'The valuation range is not available for this company, so the model cannot estimate how likely each outcome is.':
        'El rango de valoración no está disponible para esta empresa, así que el modelo no puede estimar la '
        'probabilidad de cada resultado.',
    'The base scenario is not valued, so there is no verdict.':
        'El escenario base no está valorado, así que no hay veredicto.',
    'Model verdict': 'Veredicto del modelo',
    'Buy': 'Comprar',
    'Hold': 'Mantener',
    'Sell': 'Vender',
    '{p:.0%} of the model outcomes': '{p:.0%} de los resultados del modelo',
    'What it means': 'Qué significa',
    'The model values the stock above the market price by more than the margin of safety in most outcomes.':
        'En la mayoría de los resultados, el modelo valora la acción por encima del precio de mercado en más que el '
        'margen de seguridad.',
    'The model values the stock below the market price by more than the margin of safety in most outcomes.':
        'En la mayoría de los resultados, el modelo valora la acción por debajo del precio de mercado en más que el '
        'margen de seguridad.',
    'Neither buying nor selling holds a majority of the model outcomes: keep it if you own it, but there is no strong '
    'reason to buy more or to sell.':
        'Ni comprar ni vender reúne la mayoría de los resultados del modelo: mantenla si la tienes, pero no hay una '
        'razón fuerte para comprar más ni para vender.',
    'no side reaches 50% of the outcomes': 'ningún lado llega al 50% de los resultados',
    'Probability of each verdict': 'Probabilidad de cada veredicto',
    "Share of the model's value distribution in each zone":
        'Parte de la distribución de valor del modelo que cae en cada zona',
    'Where the probabilities come from': 'De dónde salen las probabilidades',
    'Model value distribution from the conservative, base and optimistic scenarios, split at the market price ± the '
    'margin of safety':
        'Distribución de valor del modelo a partir de los escenarios conservador, base y optimista, dividida en el '
        'precio de mercado ± el margen de seguridad',
    'Market {p}': 'Mercado {p}',
    'Base {p}': 'Base {p}',
    'Intrinsic value per share (USD)': 'Valor intrínseco por acción (USD)',
    'Likelihood': 'Probabilidad relativa',
    'Buy if value is above': 'Comprar si el valor supera',
    'Sell if value is below': 'Vender si el valor es menor que',
    'Probability value is above the market price': 'Probabilidad de que el valor supere el precio de mercado',
    'Why': 'Por qué',
    "This is what the model's numbers say, not investment advice or a recommendation for your portfolio.":
        'Esto es lo que dicen los números del modelo, no asesoría de inversión ni una recomendación para tu portafolio.',
    "The spread comes from the model's conservative and optimistic scenarios; uncertainty in the discount rate and "
    "terminal growth is not included, so real outcomes are wider.":
        'La dispersión viene de los escenarios conservador y optimista del modelo; no incluye la incertidumbre de la '
        'tasa de descuento ni del crecimiento terminal, así que los resultados reales son más amplios.',
    'One scenario is not valued, so the spread is estimated from the other side and assumed symmetric.':
        'Un escenario no está valorado, así que la dispersión se estima con el otro lado y se supone simétrica.',
    '<strong>Value vs price:</strong> base value {v} against a market price of {p} ({u:+.0%}).':
        '<strong>Valor vs precio:</strong> valor base {v} frente a un precio de mercado de {p} ({u:+.0%}).',
    '<strong>Value vs price:</strong> base value {v} (midpoint of both models) against a market price of {p} ({u:+.0%}).':
        '<strong>Valor vs precio:</strong> valor base {v} (punto medio de ambos modelos) frente a un precio de mercado '
        'de {p} ({u:+.0%}).',
    '<strong>Biggest assumption:</strong> operating margin from {m0:.1%} today to {mT:.1%} in the long run{path}.':
        '<strong>Supuesto principal:</strong> margen operativo de {m0:.1%} hoy a {mT:.1%} en el largo plazo{path}.',
    ' (path to its industry margin)': ' (camino al margen de su industria)',
    '<strong>Long-term weight:</strong> {s:.0%} of the value comes from after year 10, so the verdict leans on '
    'long-run assumptions.':
        '<strong>Peso del largo plazo:</strong> {s:.0%} del valor viene de después del año 10, así que el veredicto '
        'depende de supuestos de largo plazo.',
    '<strong>Loss-making company:</strong> includes a {p:.0%} probability of failure.':
        '<strong>Empresa con pérdidas:</strong> incluye una probabilidad de quiebra de {p:.0%}.',
    "<strong>Risk and return:</strong> buying at today's price implies a {i:.1%} return against the {r:.1%} its risk "
    "requires ({a:+.1%} vs CAPM).":
        '<strong>Riesgo y rendimiento:</strong> comprar al precio de hoy implica un rendimiento de {i:.1%} frente al '
        '{r:.1%} que exige su riesgo ({a:+.1%} frente a CAPM).',
    '<strong>Data quality:</strong> some inputs are estimated or adjusted (see Model &amp; Data); treat the verdict '
    'with extra caution.':
        '<strong>Calidad de datos:</strong> algunos datos son estimados o ajustados (ver Modelo y datos); toma el '
        'veredicto con más cautela.',
    '<strong>Foreign filer:</strong> figures converted to US GAAP / USD from its Form 20-F.':
        '<strong>Emisor extranjero:</strong> cifras convertidas a US GAAP / USD desde su Form 20-F.',
    '<strong>Price to book:</strong> the market pays {m:.2f}× book value; the model justifies {j:.2f}×.':
        '<strong>Precio/valor contable:</strong> el mercado paga {m:.2f}× el valor contable; el modelo justifica {j:.2f}×.',
    '<strong>Biggest assumption:</strong> long-run ROE of {r:.1%} against a {k:.1%} cost of equity.':
        '<strong>Supuesto principal:</strong> ROE de largo plazo de {r:.1%} frente a un costo del patrimonio de {k:.1%}.',
    '<strong>Model agreement:</strong> the dividend model is {g:+.0%} from the excess-return model.':
        '<strong>Acuerdo entre modelos:</strong> el modelo de dividendos está a {g:+.0%} del de retorno en exceso.',
    # ---- loss-making companies: path to profitability
    "<strong>Loss-making company — path to profitability:</strong> its own history implies losses forever, so the "
    "margin is assumed to rise in a straight line from {m0:.1%} to its industry's {mT:.1%} in {n} years. This is an "
    "assumption, not a forecast the model has validated.":
        '<strong>Empresa con pérdidas — camino a la rentabilidad:</strong> su propia historia implica pérdidas para '
        'siempre, así que se supone que el margen sube en línea recta de {m0:.1%} al {mT:.1%} de su industria en {n} '
        'años. Es un supuesto, no una proyección que el modelo haya validado.',
    '<strong>Probability of failure {p:.0%}:</strong> value = {q:.0%} × {gc} if it gets there + {p:.0%} × {ds} if it '
    'fails (shareholders keep only net cash).':
        '<strong>Probabilidad de quiebra {p:.0%}:</strong> valor = {q:.0%} × {gc} si lo logra + {p:.0%} × {ds} si '
        'quiebra (los accionistas conservan solo la caja neta).',
    'Chance the company fails before becoming profitable. If it fails, shareholders get its net cash (or nothing). '
    'Default from cash runway: 5 or more years of cash 10%, 2–5 years 20%, 1–2 years 35%, under 1 year 50%; 5% if '
    'already profitable.':
        'Probabilidad de que la empresa quiebre antes de ser rentable. Si quiebra, los accionistas reciben su caja neta '
        '(o nada). Valor por defecto según cuántos años de caja le quedan: 5 o más años 10%, 2–5 años 20%, 1–2 años '
        '35%, menos de 1 año 50%; 5% si ya es rentable.',
    'Equity value if it becomes profitable': 'Valor del patrimonio si se vuelve rentable',
    'Equity value if it fails (net cash, floored at 0)': 'Valor del patrimonio si quiebra (caja neta, mínimo 0)',
    'Equity value shown if the company becomes profitable; the valuation then weights it with the probability of '
    'failure (see Equity bridge).':
        'Valor del patrimonio si la empresa se vuelve rentable; luego la valoración lo pondera con la probabilidad de '
        'quiebra (ver Puente al patrimonio).',
    'In this scenario the forecast never reaches a positive operating profit, so there is no going-concern terminal '
    'value to discount: the company would be worth only its net cash. Try another scenario, or adjust the long-run '
    'margin or the years to reach it under Forecast assumptions.':
        'En este escenario la proyección nunca llega a una utilidad operativa positiva, así que no hay valor terminal '
        'de empresa en marcha que descontar: la empresa valdría solo su caja neta. Prueba otro escenario, o ajusta el '
        'margen de largo plazo o los años para alcanzarlo en Supuestos de proyección.',
    'equity value is not positive (the business does not cover its net debt)':
        'el valor del patrimonio no es positivo (el negocio no cubre su deuda neta)',
    'On these forecasts the operating business is worth {ev}, which does not cover net debt of {nd}. '
    'Shareholders cannot lose more than their shares, so a negative price has no meaning: the model cannot '
    'value this company in this scenario. The market price reflects possibilities this forecast does not '
    'capture, such as a recovery, refinancing or asset sales.':
        'Con estas proyecciones el negocio operativo vale {ev}, lo que no cubre una deuda neta de {nd}. Los '
        'accionistas no pueden perder más que sus acciones, así que un precio negativo no tiene sentido: el modelo no '
        'puede valorar esta empresa en este escenario. El precio de mercado refleja posibilidades que esta proyección '
        'no recoge, como una recuperación, una refinanciación o la venta de activos.',
    'Not valued: outdated filings': 'No valorada: informes desactualizados',
    'The latest SEC annual report is for the fiscal year ending {end}, {years:.1f} years ago: the filings no '
    'longer describe the company today, so it is not valued.':
        'El último informe anual en la SEC corresponde al año fiscal que termina el {end}, hace {years:.1f} años: '
        'esos informes ya no describen la empresa actual, así que no se valora.',
    'Broker-dealer: the bank and insurer engine was tested on 142 listed banks and insurers, not on '
    'brokers or investment banks, whose earnings depend more on trading and fees. Treat these '
    'values as experimental.':
        'Corredora de valores: el motor de bancos y aseguradoras se probó con 142 bancos y aseguradoras cotizados, no '
        'con corredoras ni bancos de inversión, cuyas ganancias dependen más del trading y las comisiones. Toma estos '
        'valores como experimentales.',
    'Regulated utilities earn an allowed return on the assets regulators let them charge '
    'for (the rate base). Their heavy, debt-funded investment makes free cash flow negative '
    'for years, so a 10-year cash-flow forecast misses most of their value. They need a '
    'rate-base or dividend model.':
        'Las empresas de servicios públicos reguladas obtienen un retorno autorizado sobre los activos que el '
        'regulador les permite cobrar (la base tarifaria). Su inversión, grande y financiada con deuda, hace que el '
        'flujo de caja libre sea negativo durante años, así que una proyección de flujos a 10 años pierde la mayor '
        'parte de su valor. Necesitan un modelo de base tarifaria o de dividendos.',
    'Commodity trusts hold gold, oil or futures contracts. They are worth the market value '
    'of what they hold (net asset value), not a stream of business cash flows.':
        'Los fideicomisos de materias primas tienen oro, petróleo o contratos de futuros. Valen el valor de mercado '
        'de lo que poseen (valor neto de los activos), no un flujo de caja de un negocio.',
    'Probability of failure': 'Probabilidad de quiebra',
    'Probability of failure (%)': 'Probabilidad de quiebra (%)',
    'Probability-weighted equity value': 'Valor del patrimonio ponderado por probabilidad',
    "Target operating margin for this loss-making company: its industry's margin (Damodaran, Jan 2026), because its "
    "own history implies losses forever.":
        'Margen operativo meta para esta empresa con pérdidas: el margen de su industria (Damodaran, ene 2026), porque '
        'su propia historia implica pérdidas para siempre.',
    'The margin moves in a straight line from today to the target, then holds.':
        'El margen avanza en línea recta desde hoy hasta la meta y luego se mantiene.',
    'Years to reach the target margin': 'Años para alcanzar el margen meta',
    'in this scenario the company never becomes profitable, so it would be worth only its net cash':
        'en este escenario la empresa nunca se vuelve rentable, así que valdría solo su caja neta',
    'probability-weighted': 'ponderado por probabilidad',
    'years to target margin': 'años hasta el margen meta',
    'probability of failure': 'probabilidad de quiebra',
    # ---- bank engine (excess return + dividend discount)
    'Bank · excess return + DDM': 'Banco · retorno en exceso + DDM',
    'Bank assumptions': 'Supuestos del banco',
    'Cost of equity (CAPM)': 'Costo del patrimonio (CAPM)',
    'Beta basis': 'Base de la beta',
    'Industry: {name} (levered)': 'Industria: {name} (apalancada)',
    'Damodaran levered beta for {name} ({n} US firms, Jan 2026). For banks the levered beta is used directly: deposits '
    'are operating liabilities, so un/re-levering with debt is not meaningful.':
        'Beta apalancada de Damodaran para {name} ({n} empresas de EE. UU., ene 2026). En bancos se usa directamente la '
        'beta apalancada: los depósitos son pasivos operativos, así que desapalancar y reapalancar con deuda no tiene sentido.',
    'Yahoo regression beta {raw:.2f} with the Blume adjustment (0.67 × raw + 0.33).':
        'Beta de regresión de Yahoo {raw:.2f} con el ajuste de Blume (0.67 × bruta + 0.33).',
    'Risk-free rate': 'Tasa libre de riesgo',
    'Equity risk premium': 'Prima de riesgo del mercado',
    'Price: Yahoo Finance. Shares: {src}, {date}.': 'Precio: Yahoo Finance. Acciones: {src}, {date}.',
    'ROE today (%)': 'ROE actual (%)',
    'Long-run ROE (%)': 'ROE de largo plazo (%)',
    'Payout ratio today (%)': 'Tasa de pago actual (%)',
    'Base-scenario model values. Editing one applies it to every scenario.':
        'Valores del modelo en el escenario base. Si editas uno, se aplica a todos los escenarios.',
    'You are viewing YOUR case: bank assumptions changed from model values.':
        'Estás viendo TU caso: los supuestos del banco cambiaron respecto a los valores del modelo.',
    'Valuation blocked': 'Valoración bloqueada',
    'Total assets': 'Activos totales',
    'Deposits': 'Depósitos',
    'Excess return · {scen}': 'Retorno en exceso · {scen}',
    'Dividend discount · {scen}': 'Descuento de dividendos · {scen}',
    'Book value + PV of returns above the cost of equity': 'Valor contable + VP de los retornos sobre el costo del patrimonio',
    'PV of dividends + buybacks to common shareholders': 'VP de dividendos + recompras a los accionistas comunes',
    'Midpoint {mid} vs market price {mp}': 'Punto medio {mid} vs precio de mercado {mp}',
    'Valuation range vs market price (midpoint of both models)':
        'Rango de valoración vs precio de mercado (punto medio de ambos modelos)',
    'Book value / share': 'Valor contable / acción',
    'common equity · SEC': 'patrimonio común · SEC',
    'Justified P/B': 'P/VC justificado',
    'market P/B {pb:.2f}×': 'P/VC de mercado {pb:.2f}×',
    'CAPM': 'CAPM',
    'ROE': 'ROE',
    'latest year': 'último año',
    'Long-run ROE': 'ROE de largo plazo',
    'Model gap': 'Brecha entre modelos',
    'DDM vs excess return': 'DDM vs retorno en exceso',
    'The bank is expected to keep earning <b>{s} above</b> its cost of equity in the long run, so it is worth more '
    'than its book value.':
        'Se espera que el banco siga ganando <b>{s} por encima</b> de su costo del patrimonio en el largo plazo, así que '
        'vale más que su valor contable.',
    'In the long run the bank earns only its cost of equity, so growth adds no value and the price converges to book '
    'value.':
        'En el largo plazo el banco gana solo su costo del patrimonio, así que el crecimiento no agrega valor y el precio '
        'converge al valor contable.',
    '<b>Two models, one range.</b> With perfectly consistent inputs both give the same value. Here the excess-return '
    'model follows book value and ROE, while the DDM follows the bank&#39;s actual payout policy; a large gap means '
    'today&#39;s payout and growth differ from what the ROE path implies.':
        '<b>Dos modelos, un rango.</b> Con supuestos perfectamente consistentes ambos dan el mismo valor. Aquí el modelo '
        'de retorno en exceso sigue el valor contable y el ROE, mientras que el DDM sigue la política de pagos real del '
        'banco; una brecha grande significa que el pago y el crecimiento actuales difieren de lo que implica la '
        'trayectoria del ROE.',
    '<b>Why not FCFF:</b> deposits and borrowings are a bank&#39;s raw material, not financing, so free cash flow to '
    'the firm and WACC do not apply. Both models discount at the cost of equity.':
        '<b>Por qué no FCFF:</b> los depósitos y préstamos son la materia prima de un banco, no su financiamiento, así '
        'que el flujo de caja libre de la empresa y el WACC no aplican. Ambos modelos descuentan al costo del patrimonio.',
    'Return on equity: history and forecast': 'Rendimiento sobre el patrimonio: historia y proyección',
    "Fades from today's level to the long-run level; the dotted line is the cost of equity":
        'Converge del nivel actual al de largo plazo; la línea punteada es el costo del patrimonio',
    'Cost of equity {ke}': 'Costo del patrimonio {ke}',
    'Year': 'Año',
    'Book value, start (USD B)': 'Valor contable inicial (USD B)',
    'Net income to common (USD B)': 'Utilidad neta para comunes (USD B)',
    'Excess return (USD B)': 'Retorno en exceso (USD B)',
    'PV of excess return (USD B)': 'VP del retorno en exceso (USD B)',
    'DDM: earnings growth': 'DDM: crecimiento de utilidades',
    'DDM: payout ratio': 'DDM: tasa de pago',
    'DDM: dividends + buybacks (USD B)': 'DDM: dividendos + recompras (USD B)',
    'DDM: present value (USD B)': 'DDM: valor presente (USD B)',
    '10-year projection · {scen}': 'Proyección a 10 años · {scen}',
    'Valuation bridge · {scen}': 'Puente de valoración · {scen}',
    'From book value to equity value, and from payouts to equity value':
        'Del valor contable al valor del patrimonio, y de los pagos al valor del patrimonio',
    'Book value': 'Valor contable',
    'PV excess returns': 'VP retornos en exceso',
    'PV terminal': 'VP terminal',
    'PV dividends + buybacks': 'VP dividendos + recompras',
    'Excess return model (USD B)': 'Modelo de retorno en exceso (USD B)',
    'Dividend discount model (USD B)': 'Modelo de descuento de dividendos (USD B)',
    'Terminal value share': 'Peso del valor terminal',
    'Shares': 'Acciones',
    'Value per share': 'Valor por acción',
    'Implied P/B': 'P/VC implícito',
    'Excess return': 'Retorno en exceso',
    'Dividend discount': 'Descuento de dividendos',
    'Model': 'Modelo',
    'Cost of equity × terminal growth sensitivity': 'Sensibilidad costo del patrimonio × crecimiento terminal',
    '{scen} scenario · value per share and upside vs market price':
        'Escenario {scen} · valor por acción y potencial vs precio de mercado',
    'Colour midpoint = market price (${mp:,.2f}). Outlined cell = current inputs. N/A = cost of equity not above growth, '
    'or long-run ROE not above growth.':
        'Punto medio del color = precio de mercado (${mp:,.2f}). Celda marcada = supuestos actuales. N/A = costo del '
        'patrimonio no mayor que el crecimiento, o ROE de largo plazo no mayor que el crecimiento.',
    'No implied return: the market price is outside the values the excess-return model produces for a cost of equity '
    'between terminal growth and 40%.':
        'Sin rendimiento implícito: el precio de mercado está fuera de los valores que produce el modelo de retorno en '
        'exceso con un costo del patrimonio entre el crecimiento terminal y 40%.',
    "Implied return = cost of equity at which the excess-return value equals the market price. The beta that would "
    "justify today's price is {bi:.2f}.":
        'Rendimiento implícito = costo del patrimonio con el que el valor por retorno en exceso iguala el precio de '
        'mercado. La beta que justificaría el precio actual es {bi:.2f}.',
    'Where each assumption comes from, and the SEC history behind it':
        'De dónde viene cada supuesto y la historia de la SEC que lo respalda',
    'The bank engine has not been backtested out of sample yet (the FCFF model has). Fade speed and scenario rules are '
    'economic assumptions. Use the range, not a single number.':
        'El motor bancario aún no se ha probado fuera de muestra (el modelo FCFF sí). La velocidad de convergencia y las '
        'reglas de escenarios son supuestos económicos. Usa el rango, no un solo número.',
    'SEC history (USD B unless noted)': 'Historia SEC (USD B salvo indicación)',
    'SEC tags and data notes': 'Etiquetas SEC y notas de datos',
    'Method: excess-return (residual income) model and two-stage dividend discount model on total payout, both '
    'discounted at the CAPM cost of equity; ROE fades from its recent level to its long-run level.':
        'Método: modelo de retorno en exceso (ingreso residual) y modelo de descuento de dividendos en dos etapas sobre '
        'el pago total, ambos descontados al costo del patrimonio CAPM; el ROE converge de su nivel reciente al de '
        'largo plazo.',
    # driver and history labels
    'ROE today': 'ROE actual',
    'Fade speed': 'Velocidad de convergencia',
    'Book value growth today': 'Crecimiento del valor contable actual',
    'Payout ratio today': 'Tasa de pago actual',
    'Sustainable growth today': 'Crecimiento sostenible actual',
    'Stable payout ratio': 'Tasa de pago estable',
    'Normalized earnings': 'Utilidad normalizada',
    'Common book value': 'Valor contable común',
    'Net income to common': 'Utilidad neta para comunes',
    'Common equity': 'Patrimonio común',
    'Tangible common equity': 'Patrimonio común tangible',
    'ROTCE': 'ROTCE',
    'Common dividends': 'Dividendos comunes',
    'Buybacks': 'Recompras',
    'Payout ratio': 'Tasa de pago',
    'Net interest income': 'Ingreso neto por intereses',
    'Noninterest income': 'Ingresos no financieros',
    'Credit provisions': 'Provisiones de crédito',
    'Diluted EPS': 'UPA diluida',
    'Security Market Line': 'Línea del mercado de valores (SML)',
    '{scen} scenario · CAPM required return vs the return implied by the market price':
        'Escenario {scen} · rendimiento requerido por CAPM vs el implícito en el precio de mercado',
    'Needs the automatic discount rate': 'Requiere la tasa de descuento automática',
    'The Security Market Line is built from the beta, risk-free rate and equity risk premium. With a manual WACC those '
    'inputs are unknown; switch the discount rate to Automatic Calculation in the sidebar.':
        'La línea del mercado de valores se construye con la beta, la tasa libre de riesgo y la prima de riesgo del '
        'mercado. Con un WACC manual esos datos no se conocen; cambia la tasa de descuento a Cálculo automático en la '
        'barra lateral.',
    'Required return': 'Rendimiento requerido',
    'Implied return': 'Rendimiento implícito',
    'Alpha': 'Alfa',
    '{rf} + {b:.2f} × {erp}': '{rf} + {b:.2f} × {erp}',
    'at market price {mp}': 'al precio de mercado {mp}',
    'implied − required': 'implícito − requerido',
    'Reference': 'Referencia',
    'Risk-free': 'Libre de riesgo',
    'Market': 'Mercado',
    'Expected return (%)': 'Rendimiento esperado (%)',
    'stock regression (Blume)': 'regresión de la acción (Blume)',
    'No implied return: the market price is outside the values the model produces for a discount rate between '
    'terminal growth and 40%.':
        'Sin rendimiento implícito: el precio de mercado está fuera de los valores que el modelo produce con una tasa '
        'de descuento entre el crecimiento terminal y 40%.',
    'Above the line: at {mp} the stock offers more return than CAPM requires for its beta — it looks undervalued for '
    'its risk, if the forecast comes true.':
        'Sobre la línea: a {mp} la acción ofrece más rendimiento del que CAPM exige para su beta — parece '
        'infravalorada para su riesgo, si se cumple la proyección.',
    'Below the line: at {mp} the stock offers less return than CAPM requires for its beta — it looks overvalued for '
    'its risk, if the forecast comes true.':
        'Bajo la línea: a {mp} la acción ofrece menos rendimiento del que CAPM exige para su beta — parece '
        'sobrevalorada para su riesgo, si se cumple la proyección.',
    "Implied return = cost of equity that makes the DCF value equal the market price (implied WACC {w}, capital weights "
    "at the market price). The beta that would justify today's price is {bi:.2f}.":
        'Rendimiento implícito = costo del patrimonio con el que el valor DCF iguala el precio de mercado (WACC implícito '
        '{w}, pesos de capital al precio de mercado). La beta que justificaría el precio actual es {bi:.2f}.',
    'Scenario': 'Escenario',
    'Conservative': 'Conservador',
    'Base': 'Base',
    'Optimistic': 'Optimista',
    'Not valued in the {scen} scenario': 'No valorada en el escenario {scen}',
    'In this scenario the forecast never reaches a positive operating profit, so there is no going-concern terminal '
    'value to discount. Intrinsic does not value loss-making companies yet; try another scenario if one is '
    'available, or adjust the long-run margin under Forecast assumptions.':
        'En este escenario la proyección nunca alcanza una utilidad operativa positiva, así que no hay un valor '
        'terminal de empresa en marcha que descontar. Intrinsic todavía no valora empresas con pérdidas; prueba otro '
        'escenario si está disponible o ajusta el margen de largo plazo en Supuestos de proyección.',
    'Some inputs are estimated or adjusted — see Model & Data for details.':
        'Algunos datos son estimados o ajustados — ver Modelo y datos para más detalle.',
    'Your case': 'Tu caso',
    'You are viewing YOUR case: <b>{fields}</b> changed from model values. Use "Reset to model values" in the '
    'sidebar to go back.':
        'Estás viendo TU caso: cambiaste <b>{fields}</b> respecto de los valores del modelo. Usa "Volver a los '
        'valores del modelo" en la barra lateral para regresar.',
    'revenue growth': 'crecimiento de ingresos',
    'long-run margin': 'margen de largo plazo',
    'fixed assets per $ of revenue': 'activos fijos por $ de ingresos',
    'working capital': 'capital de trabajo',
    'tax rate': 'tasa impositiva',

    # ---- company strip
    'Market price · USD': 'Precio de mercado · USD',
    'Market cap': 'Capitalización',
    'price × shares outstanding': 'precio × acciones en circulación',
    'Financials': 'Estados financieros',
    '{n} 10-K years · FYE {fye}': '{n} años de 10-K · cierre {fye}',
    'Balance sheet': 'Balance',
    'Industry (SIC)': 'Industria (SIC)',
    'Data status': 'Estado de los datos',
    'Complete': 'Completo',
    'Degraded': 'Degradado',
    'see Model & Data': 'ver Modelo y datos',
    'Latest market reference': 'Última referencia de mercado',

    # ---- overview
    'Model estimate · {scen}': 'Estimación del modelo · {scen}',
    'Intrinsic value per share · 10-year FCFF DCF': 'Valor intrínseco por acción · DCF FCFF a 10 años',
    'Market · your input': 'Mercado · tu dato',
    'Live market data': 'Datos de mercado en vivo',
    'Implied': 'Implícito',
    'Upside': 'Potencial alza',
    'Downside': 'Potencial baja',
    '{word} · intrinsic vs market': '{word} · intrínseco vs mercado',
    'Valuation range vs market price': 'Rango de valoración vs precio de mercado',
    'Enterprise value': 'Valor de la empresa',
    'PV FCFF + PV terminal': 'VP FCFF + VP terminal',
    'Equity value': 'Valor del patrimonio',
    'EV − net debt': 'VE − deuda neta',
    'Net debt': 'Deuda neta',
    'SEC balance sheet': 'Balance SEC',
    'manual override': 'ingreso manual',
    'sourced inputs · editable': 'datos con fuente · editables',
    'your input': 'tu dato',
    'default · editable': 'por defecto · editable',
    'Terminal share of EV': 'Peso terminal en el VE',
    'value after year 10': 'valor después del año 10',
    'Not valued: {scenarios} scenario — {reasons}.': 'No valorado: escenario {scenarios} — {reasons}.',
    'no positive terminal operating profit': 'sin utilidad operativa terminal positiva',
    'Market price is above the optimistic case': 'El precio de mercado está por encima del caso optimista',
    'Market price is below the conservative case': 'El precio de mercado está por debajo del caso conservador',
    'Market price is inside the model range': 'El precio de mercado está dentro del rango del modelo',
    "The market price (${mp:,.2f}) is ABOVE even the optimistic scenario (${hi:,.2f}): the market expects more "
    "growth, margin or longer-lasting advantages than the model's optimistic case.":
        'El precio de mercado (${mp:,.2f}) está POR ENCIMA incluso del escenario optimista (${hi:,.2f}): el mercado '
        'espera más crecimiento, margen o ventajas más duraderas que el caso optimista del modelo.',
    "The market price (${mp:,.2f}) is BELOW even the conservative scenario (${lo:,.2f}): the market is more "
    "pessimistic than the model's conservative case.":
        'El precio de mercado (${mp:,.2f}) está POR DEBAJO incluso del escenario conservador (${lo:,.2f}): el mercado '
        'es más pesimista que el caso conservador del modelo.',
    "The market price (${mp:,.2f}) is INSIDE the model's range (${lo:,.2f} – ${hi:,.2f}): the market's expectations "
    "are consistent with the model's uncertainty.":
        'El precio de mercado (${mp:,.2f}) está DENTRO del rango del modelo (${lo:,.2f} – ${hi:,.2f}): las '
        'expectativas del mercado son consistentes con la incertidumbre del modelo.',
    'falls': 'baja',
    'rises': 'sube',
    'stays': 'se mantiene',
    'to': 'a',
    'near': 'cerca de',
    '<strong>Biggest assumption — operating margin:</strong> the forecast assumes it {move} from {m0:.1%} (latest '
    'year) {prep} {mT:.1%} in the long run ({note}). ':
        '<strong>Supuesto más importante — margen operativo:</strong> la proyección supone que {move} de {m0:.1%} '
        '(último año) {prep} {mT:.1%} en el largo plazo ({note}). ',
    'Tested out of sample, this anchor beat recent-level alternatives on average, but a company whose business '
    'changed for good would be undervalued. ':
        'Probado fuera de muestra, este ancla superó en promedio a las alternativas basadas en niveles recientes, '
        'pero una empresa cuyo negocio cambió para siempre quedaría subvalorada. ',
    'Change it under <em>Forecast assumptions</em> to test your own view.':
        'Cámbialo en <em>Supuestos de proyección</em> para probar tu propia visión.',
    'What this means': 'Qué significa',
    '<strong>Terminal value:</strong> {share:.0%} of enterprise value comes from cash flows after year 10.':
        '<strong>Valor terminal:</strong> el {share:.0%} del valor de la empresa proviene de flujos después del año 10.',
    "<strong>How to read the range:</strong> conservative/optimistic come from the model's measured forecast "
    "errors (20th/80th percentile), not from arbitrary ±%.":
        '<strong>Cómo leer el rango:</strong> conservador/optimista salen de los errores de proyección medidos del '
        'modelo (percentiles 20/80), no de un ±% arbitrario.',
    'Data complete': 'Datos completos',
    '{n} warnings': '{n} advertencias',
    '{n} notes': '{n} notas',
    'Model transparency': 'Transparencia del modelo',
    '<strong>Validated:</strong> revenue and EBIT-margin forecasts, out of sample.<br><strong>Not validated:</strong> '
    'CapEx, D&amp;A, working-capital paths and the final valuation. Read the range, not a single number. Details '
    'under <em>Model &amp; Data</em>.':
        '<strong>Validado:</strong> proyecciones de ingresos y margen EBIT, fuera de muestra.<br><strong>No '
        'validado:</strong> trayectorias de CapEx, D&amp;A, capital de trabajo y la valoración final. Lee el rango, no '
        'un solo número. Detalles en <em>Modelo y datos</em>.',
    'company median of {n} prior years; no industry shrinkage yet':
        'mediana de la empresa en los {n} años anteriores; aún sin ajuste por industria',
    'Market data & capital structure': 'Datos de mercado y estructura de capital',
    'Net debt used (negative = net cash)': 'Deuda neta usada (negativa = caja neta)',
    'Shares used': 'Acciones usadas',
    'Share source': 'Fuente de las acciones',
    'SEC balance date': 'Fecha del balance SEC',

    # ---- forecast section
    'Financial forecast': 'Proyección financiera',
    '{scen} scenario · USD millions · years 1–5 forecast, years 6–10 fade to steady state before the terminal value':
        'Escenario {scen} · millones de USD · años 1–5 de proyección, años 6–10 de convergencia antes del valor terminal',
    'Reported': 'Reportado',
    'Revenue': 'Ingresos',
    'USD billions': 'Miles de millones USD',
    'Reported 10-K history and the three scenarios': 'Historia reportada en el 10-K y los tres escenarios',
    'EBIT margin (reported)': 'Margen EBIT (reportado)',
    'Growth (reported)': 'Crecimiento (reportado)',
    'EBIT margin': 'Margen EBIT',
    'Revenue growth': 'Crecimiento de ingresos',
    'Revenue growth and EBIT margin': 'Crecimiento de ingresos y margen EBIT',
    '{scen} scenario vs reported history': 'Escenario {scen} vs historia reportada',
    'Free cash flow to the firm': 'Flujo de caja libre de la empresa',
    'NOPAT + D&A − CapEx − change in NWC': 'NOPAT + D&A − CapEx − cambio en capital de trabajo',
    'CapEx (reported)': 'CapEx (reportado)',
    'CapEx and D&A': 'CapEx y D&A',
    'From the PP&E roll-forward, so the two stay consistent': 'Del roll-forward del activo fijo, para que ambos sean consistentes',
    'Forecast →': 'Proyección →',
    'USD millions': 'Millones de USD',
    'Growth': 'Crecimiento',
    'Change in NWC': 'Cambio en capital de trabajo',
    'A = reported (SEC 10-K, FY{y}); E = model estimate. Years 6–10 (dimmed) complete the fade to steady state. '
    'Negative values in parentheses.':
        'A = reportado (10-K de la SEC, año fiscal {y}); E = estimación del modelo. Los años 6–10 (atenuados) completan '
        'la convergencia. Valores negativos entre paréntesis.',
    'Download forecast CSV': 'Descargar proyección (CSV)',

    # ---- valuation section
    'DCF valuation breakdown': 'Desglose de la valoración DCF',
    '{scen} scenario · from free cash flow to value per share': 'Escenario {scen} · del flujo de caja libre al valor por acción',
    'PV of forecast FCFF (10 years)': 'VP del FCFF proyectado (10 años)',
    'PV of terminal value': 'VP del valor terminal',
    'Net debt (negative = net cash)': 'Deuda neta (negativa = caja neta)',
    'Diluted shares': 'Acciones diluidas',
    'Intrinsic value / share': 'Valor intrínseco / acción',
    'Equity bridge': 'Puente al patrimonio',
    'Metric': 'Métrica',
    'Value': 'Valor',
    'steady-state reinvestment (advantages persist)': 'reinversión de estado estable (las ventajas persisten)',
    'RONIC = WACC (advantages fade)': 'RONIC = WACC (las ventajas se desvanecen)',
    'Terminal value': 'Valor terminal',
    'Method': 'Método',
    'Reinvestment rate': 'Tasa de reinversión',
    '{x:.1%} of NOPAT': '{x:.1%} del NOPAT',
    'Implied RONIC': 'RONIC implícito',
    'Share of enterprise value': 'Peso en el valor de la empresa',
    'Balance date {date} · Debt: {debt} · Non-operating investments at book value (verify their income is excluded '
    'from EBIT).':
        'Fecha del balance {date} · Deuda: {debt} · Inversiones no operativas a valor en libros (verifica que su '
        'ingreso esté excluido del EBIT).',
    'How the value builds up': 'Cómo se construye el valor',
    "Present value of each year's free cash flow, then the terminal value → enterprise value":
        'Valor presente del flujo de caja libre de cada año, luego el valor terminal → valor de la empresa',
    'Enterprise Value': 'Valor de la empresa',
    'Total debt (incl. finance leases)': 'Deuda total (incl. arrendamientos financieros)',
    'Cash & equivalents': 'Efectivo y equivalentes',
    'Short-term investments': 'Inversiones de corto plazo',
    'Equity-method investments': 'Inversiones por método de participación',
    'Long-term marketable securities': 'Valores negociables de largo plazo',
    'Equity Value': 'Valor del patrimonio',
    'From enterprise value to equity value': 'Del valor de la empresa al valor del patrimonio',
    'Debt is deducted; cash, short-term and non-operating investments are added':
        'Se resta la deuda; se suman la caja, las inversiones de corto plazo y las no operativas',

    # ---- sensitivity
    'WACC × terminal growth sensitivity': 'Sensibilidad WACC × crecimiento terminal',
    '{scen} scenario · intrinsic value per share and upside vs market price':
        'Escenario {scen} · valor intrínseco por acción y potencial vs precio de mercado',
    'Colour midpoint = market price (${mp:,.2f}): green cells are above the market, red below. Outlined cell = '
    'current inputs. N/A = WACC not above growth, or no positive terminal profit.':
        'Punto medio del color = precio de mercado (${mp:,.2f}): las celdas verdes están por encima del mercado y las '
        'rojas por debajo. Celda remarcada = datos actuales. N/A = WACC no mayor que el crecimiento, o sin utilidad '
        'terminal positiva.',
    'Download Sensitivity CSV': 'Descargar sensibilidad (CSV)',

    # ---- model & data
    'Model & data': 'Modelo y datos',
    'What is validated, where each assumption comes from, and every data check':
        'Qué está validado, de dónde sale cada supuesto y todas las revisiones de datos',
    'Validated out of sample': 'Validado fuera de muestra',
    'Revenue and EBIT-margin forecasts passed <strong>{ok}/{n}</strong> pre-registered out-of-sample criteria '
    '(fresh companies, parameters estimated with data ≤2018, forecasts 2019–2025).':
        'Las proyecciones de ingresos y margen EBIT cumplieron <strong>{ok}/{n}</strong> criterios fuera de muestra '
        'registrados de antemano (empresas nuevas, parámetros estimados con datos ≤2018, proyecciones 2019–2025).',
    'Not validated': 'No validado',
    'What is NOT validated: CapEx, D&amp;A and working-capital paths (consistent by construction, not tested as '
    'forecasts) and the final valuation. Use the range, not a single number.':
        'Lo que NO está validado: las trayectorias de CapEx, D&amp;A y capital de trabajo (consistentes por '
        'construcción, no probadas como proyecciones) y la valoración final. Usa el rango, no un solo número.',
    'Assumptions and where each comes from': 'Supuestos y de dónde sale cada uno',
    'Company data': 'Dato de la empresa',
    'Calibrated (panel)': 'Calibrado (panel)',
    'Economic assumption': 'Supuesto económico',
    'Your input': 'Tu dato',
    'Driver': 'Variable',
    'Source': 'Fuente',
    'Explanation': 'Explicación',
    'Data quality and consistency checks': 'Calidad de datos y revisiones de consistencia',
    'No blockers': 'Sin bloqueos',
    'No degradations': 'Sin degradaciones',
    'Required SEC inputs were found for this scenario.': 'Se encontraron los datos requeridos de la SEC para este escenario.',
    'Notes': 'Notas',
    'Consistency checks and capital flags': 'Revisiones de consistencia y alertas de capital',
    'Method: driver-based FCFF with panel-calibrated mean reversion (2,578 US companies), PP&E roll-forward, full '
    'operating NWC, capitalised R&D and steady-state terminal reinvestment.':
        'Método: FCFF basado en impulsores con reversión a la media calibrada en un panel (2.578 empresas de EE. UU.), '
        'roll-forward del activo fijo, capital de trabajo operativo completo, I+D capitalizado y reinversión terminal '
        'de estado estable.',
    'Explanations in this table come from the valuation engine and are shown in English.':
        'Las explicaciones de esta tabla vienen del motor de valoración y se muestran en inglés.',

    # ---- acronyms used as row labels (identical in Spanish)
    'CapEx': 'CapEx', 'D&A': 'D&A', 'EBIT': 'EBIT', 'FCFF': 'FCFF', 'NOPAT': 'NOPAT', 'ROIC': 'ROIC',

    # ---- range bar / legend
    'USD per share': 'USD por acción',
    'MKT': 'MERC.',
    '(selected)': '(seleccionado)',
    'Band = conservative → optimistic': 'Banda = conservador → optimista',
    # ---- insurer engine
    '<b>Equity portfolio at market:</b> the {p} portfolio of listed stocks (market value net of the tax on its unrealised gain) is taken out of book value and earnings and added back at that value, since it is expected to earn just its required return. The models value the rest: underwriting, investment income on float and the operating companies.':
        '<b>Cartera de acciones a valor de mercado:</b> la cartera de acciones cotizadas de {p} (valor de mercado neto del impuesto sobre su ganancia no realizada) se separa del valor en libros y de las utilidades y se suma de nuevo por ese valor, porque se espera que rinda justo su rendimiento requerido. Los modelos valoran el resto: la suscripción de seguros, el ingreso por invertir el float y las empresas operativas.',
    '<b>Operating figures:</b> gains on equity securities, which since 2018 run through net income with the stock market, are excluded from earnings and ROE, and book value excludes AOCI (bond prices moving with interest rates).':
        '<b>Cifras operativas:</b> las ganancias en acciones, que desde 2018 pasan por la utilidad neta al ritmo de la bolsa, se excluyen de las utilidades y del ROE, y el valor en libros excluye el AOCI (precios de bonos que se mueven con las tasas de interés).',
    '<b>Two models, one range.</b> With perfectly consistent inputs both give the same value. Here the excess-return model follows book value and ROE, while the DDM follows the company&#39;s actual payout policy; a large gap means today&#39;s payout and growth differ from what the ROE path implies.':
        '<b>Dos modelos, un rango.</b> Con supuestos perfectamente coherentes, ambos dan el mismo valor. Aquí el modelo de rendimiento en exceso sigue el valor en libros y el ROE, y el DDM sigue la política real de reparto de la empresa; una brecha grande significa que el reparto y el crecimiento de hoy difieren de lo que implica la trayectoria del ROE.',
    '<b>Why not FCFF:</b> an insurer invests premiums before paying claims; policyholder reserves are operating liabilities, not financing, so free cash flow to the firm and WACC do not apply. Both models discount at the cost of equity.':
        '<b>Por qué no FCFF:</b> una aseguradora invierte las primas antes de pagar los siniestros; las reservas de los asegurados son pasivos operativos, no financiamiento, así que el flujo de caja libre de la firma y el WACC no aplican. Ambos modelos descuentan al costo del patrimonio.',
    'Damodaran levered beta for {name} ({n} US firms, Jan 2026). For insurers the levered beta is used directly: policyholder reserves are operating liabilities, so un/re-levering with debt is not meaningful.':
        'Beta apalancada de Damodaran para {name} ({n} empresas de EE. UU., ene 2026). En aseguradoras se usa directamente la beta apalancada: las reservas de los asegurados son pasivos operativos, así que desapalancar y reapalancar con deuda no tiene sentido.',
    'Equity portfolio':
        'Cartera de acciones',
    'equity portfolio':
        'cartera de acciones',
    'In the long run the company earns only its cost of equity, so growth adds no value and the price converges to book value.':
        'A largo plazo la empresa gana solo su costo del patrimonio, así que el crecimiento no agrega valor y el precio converge al valor en libros.',
    'Insurer assumptions':
        'Supuestos de la aseguradora',
    'Insurer · excess return + DDM':
        'Aseguradora · rendimiento en exceso + DDM',
    'Insurers: operating earnings exclude gains on equity securities, book value excludes AOCI, and a large equity portfolio is valued at market net of tax.':
        'Aseguradoras: las utilidades operativas excluyen las ganancias en acciones, el valor en libros excluye el AOCI y una cartera de acciones grande se valora a precio de mercado neta de impuestos.',
    'Operating ROE':
        'ROE operativo',
    'Operating book value':
        'Valor en libros operativo',
    'Operating earnings':
        'Utilidad operativa',
    'Operating earnings (USD B)':
        'Utilidad operativa (USD mil M)',
    'Premiums earned':
        'Primas devengadas',
    'ROE and payout are on operating earnings (equity-security gains excluded).':
        'El ROE y el reparto se calculan sobre la utilidad operativa (sin las ganancias en acciones).',
    'The company is expected to keep earning <b>{s} above</b> its cost of equity in the long run, so it is worth more than its book value.':
        'Se espera que la empresa siga ganando <b>{s} por encima</b> de su costo del patrimonio a largo plazo, así que vale más que su valor en libros.',
    'The insurer engine has not been backtested out of sample yet (the FCFF model has). Fade speed, scenario rules, the 21% tax on portfolio gains and, when untagged, the portfolio dividend yield are economic assumptions. Use the range, not a single number.':
        'El motor de aseguradoras todavía no tiene un backtest fuera de muestra (el modelo FCFF sí). La velocidad de convergencia, las reglas de los escenarios, el impuesto del 21% sobre las ganancias de la cartera y, cuando no está etiquetado, el rendimiento por dividendos de la cartera son supuestos económicos. Usa el rango, no un solo número.',
    'You are viewing YOUR case: insurer assumptions changed from model values.':
        'Estás viendo TU caso: cambiaste supuestos de la aseguradora respecto a los valores del modelo.',
    'adjusted book · SEC':
        'libros ajustados · SEC',
    'kept in operating book':
        'se mantiene en libros operativos',
    'market value net of tax':
        'valor de mercado neto de impuestos',
    'of which equity portfolio':
        'de ello, cartera de acciones',
    'Reported net income to common':
        'Utilidad neta reportada a comunes',
    'Gains on equity securities':
        'Ganancias en acciones',
    'Portfolio dividends (after tax)':
        'Dividendos de la cartera (después de impuestos)',
    'Reported common equity':
        'Patrimonio común reportado',
    'AOCI':
        'AOCI (otro resultado integral acumulado)',
    'Equity portfolio (after tax)':
        'Cartera de acciones (neta de impuestos)',
    'Net investment income':
        'Ingreso neto por inversiones',
    'market capitalisation ÷ price (Yahoo Finance): all share classes in units of the quoted class; the SEC cover page has no current total':
        'capitalización ÷ precio (Yahoo Finance): todas las clases de acciones en unidades de la clase cotizada; la portada del 10-K no trae un total actual',
}

GLOSSARY_ES = {
    'Excess return model': ('Modelo de retorno en exceso', 'Valor del banco = valor contable común + valor presente de '
                            'las utilidades por encima del costo del patrimonio ((ROE − Ke) × valor contable) durante '
                            'los próximos 10 años. Después del año 10 el modelo supone que la competencia elimina la '
                            'ventaja (el valor por defecto probado).'),
    'Dividend discount model': ('Modelo de descuento de dividendos', 'Valor del banco = valor presente de dividendos y '
                                'recompras a los accionistas comunes, en dos etapas: pago y crecimiento actuales, luego '
                                'una fase estable.'),
    'Book value': ('Valor contable', 'Patrimonio común en el balance (patrimonio total − acciones preferentes), por acción.'),
    'Justified P/B': ('P/VC justificado', 'Relación precio/valor contable que respalda el modelo de retorno en exceso: '
                      'valor del patrimonio / valor contable. Mayor que 1 solo si el ROE supera el costo del '
                      'patrimonio durante los 10 años de proyección.'),
    'Cost of equity': ('Costo del patrimonio', 'Rendimiento que exigen los accionistas (CAPM: tasa libre de riesgo + beta × '
                       'prima de riesgo). Los bancos se descuentan a esta tasa, no al WACC.'),
    'ROE': ('ROE', 'Rendimiento sobre el patrimonio: utilidad neta para comunes / patrimonio común al inicio del año.'),
    'Long-run ROE': ('ROE de largo plazo', 'ROE hacia el que se mueve el banco durante los 10 años de proyección; '
                     'su diferencia con el costo del patrimonio genera el valor. Después del año 10 el patrimonio '
                     'nuevo gana solo su costo.'),
    'Model gap': ('Brecha entre modelos', 'Valor por descuento de dividendos vs valor por retorno en exceso. Una brecha '
                  'grande indica una política de pagos o crecimiento que no coincide con la trayectoria del ROE.'),
    'Security Market Line': ('Línea del mercado de valores', 'Recta del CAPM: rendimiento requerido = tasa libre de '
                             'riesgo + beta × prima de riesgo del mercado. Toda acción con precio justo está sobre ella.'),
    'Beta': ('Beta', 'Sensibilidad de la acción al mercado. Beta 1 se mueve con el mercado; mayor que 1 lo amplifica.'),
    'Required return': ('Rendimiento requerido', 'Rendimiento que exigen los inversionistas por el riesgo de la acción: '
                        'el costo del patrimonio según CAPM, un punto sobre la recta.'),
    'Implied return': ('Rendimiento implícito', 'Costo del patrimonio con el que el valor DCF iguala el precio de mercado '
                       'actual: lo que se gana comprando a ese precio si se cumple la proyección. Se obtiene resolviendo '
                       'la valoración para la tasa de descuento; en empresas no financieras, el WACC implícito se '
                       'convierte en costo del patrimonio ponderando el patrimonio al precio de mercado × acciones diluidas, que '
                       'es exactamente el valor DCF del patrimonio a esa tasa.'),
    'Excess return vs CAPM': ('Exceso de rendimiento frente a CAPM', 'Rendimiento implícito − requerido, ambos costos del '
                              'patrimonio. Positivo (sobre la recta) = barata para su riesgo; negativo = cara. Es una '
                              'diferencia ex ante condicionada a la proyección, no el alfa de Jensen, que se mide con '
                              'rendimientos realizados.'),
    'Intrinsic value': ('Valor intrínseco', 'Valor justo estimado por acción: valor presente de los flujos de caja '
                        'libres proyectados más el valor terminal, menos la deuda neta, dividido por las acciones diluidas.'),
    'Market price': ('Precio de mercado', 'Referencia actual del precio de la acción (Yahoo Finance o tu dato manual).'),
    'Upside / downside': ('Potencial alza / baja', 'Valor intrínseco vs precio de mercado: (intrínseco / mercado − 1) × 100.'),
    'WACC': ('WACC', 'Costo de capital promedio ponderado: la tasa con que se descuentan los flujos futuros. Un WACC '
             'más alto → menor valor.'),
    'Conservative': ('Conservador', 'Lo que vale la acción si las cosas salen peor de lo esperado. Ingresos y margen '
                     'quedan en el percentil 20 de los errores pasados del modelo (solo 1 de cada 5 pronósticos salió '
                     'peor), y después del año 10 la nueva inversión rinde solo su costo de capital, así que crecer no '
                     'agrega valor.'),
    'Base': ('Base', 'El caso central: el camino más probable. El crecimiento baja desde su último nivel hacia el de una '
             'empresa típica y luego a la tasa terminal; el margen se acerca a la mediana histórica de la propia empresa.'),
    'Optimistic': ('Optimista', 'Lo que vale la acción si las cosas salen mejor de lo esperado. Ingresos y margen quedan '
                   'en el percentil 80 de los errores pasados del modelo (solo 1 de cada 5 pronósticos salió mejor). Es '
                   'un buen resultado, no el mejor posible.'),
    'Scenario': ('Escenario', 'Conservador y optimista usan los percentiles 20 y 80 de los errores reales fuera de '
                 'muestra del modelo para ingresos y margen. El conservador además supone que las ventajas '
                 'competitivas se desvanecen (las nuevas inversiones solo rinden el WACC).'),
    'Revenue growth': ('Crecimiento de ingresos', 'Cambio anual esperado en las ventas. El modelo parte del último '
                       'año y se desacelera hacia el crecimiento de largo plazo a la velocidad observada en miles de '
                       'empresas.'),
    'EBIT': ('EBIT', 'Utilidad antes de intereses e impuestos: utilidad operativa.'),
    'EBIT margin': ('Margen EBIT', 'EBIT como porcentaje de los ingresos.'),
    'NOPAT': ('NOPAT', 'Utilidad operativa neta después de impuestos: EBIT × (1 − tasa impositiva). Con el I+D '
              'capitalizado, el I+D se suma de vuelta y se carga su amortización.'),
    'D&A': ('D&A', 'Depreciación y amortización: costo no monetario de usar activos fijos, que se suma de vuelta al '
            'flujo de caja.'),
    'CapEx': ('CapEx', 'Inversión de capital: efectivo invertido en activos de largo plazo. En este modelo, CapEx = '
              'crecimiento del activo fijo + depreciación (+ activos que salen sin depreciarse), así CapEx y D&A son '
              'consistentes.'),
    'Change in NWC': ('Cambio en capital de trabajo', 'Cambio en el capital de trabajo operativo (cuentas por cobrar + '
                      'inventario − cuentas por pagar, etc.). Negativo significa que el crecimiento libera caja '
                      '(p. ej. Amazon).'),
    'FCFF': ('FCFF', 'Flujo de caja libre de la empresa: NOPAT + D&A − CapEx − cambio en capital de trabajo. Caja '
             'disponible para todos los inversionistas.'),
    'ROIC': ('ROIC', 'Retorno sobre el capital invertido: NOPAT / capital operativo al inicio del año.'),
    'Reinvestment rate': ('Tasa de reinversión', 'Parte del NOPAT que se reinvierte (CapEx neto + capital de trabajo + '
                          'I+D) para financiar el crecimiento.'),
    'PV of FCFF': ('VP del FCFF', 'Valor presente de los 10 flujos de caja libres proyectados, descontados al WACC.'),
    'Terminal value': ('Valor terminal', 'Valor de todos los flujos después del año 10, creciendo a la tasa terminal. '
                       'Descuenta la reinversión necesaria para sostener ese crecimiento.'),
    'Enterprise value': ('Valor de la empresa', 'Valor del negocio operativo: VP del FCFF + VP del valor terminal.'),
    'Net debt': ('Deuda neta', 'Deuda (incl. arrendamientos financieros) − caja − inversiones de corto plazo − '
                 'inversiones no operativas. Negativa = caja neta.'),
    'Equity value': ('Valor del patrimonio', 'Valor de la empresa − deuda neta: el valor que pertenece a los accionistas.'),
    'Terminal growth': ('Crecimiento terminal', 'Crecimiento perpetuo después del año 10. Debe ser menor que el WACC; '
                        'normalmente ≤ crecimiento del PIB de largo plazo.'),
    'Sensitivity matrix': ('Matriz de sensibilidad', 'Valor intrínseco por acción para distintas combinaciones de WACC '
                           'y crecimiento terminal. No es un pronóstico de probabilidades.'),
    'Terminal share': ('Peso terminal', 'Parte del valor de la empresa que proviene de flujos después del año 10 '
                       '(VP del valor terminal / VE).'),
}
