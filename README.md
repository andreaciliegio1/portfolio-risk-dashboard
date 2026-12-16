# Portfolio Risk Dashboard

**Author:** Andrea Ciliegio — MSc Finance & Risk Management, Sapienza University of Rome

A Python portfolio-risk analytics project that measures market risk the way a
risk desk would: **Value-at-Risk and Expected Shortfall (historical and
parametric), stress tests, drawdown, volatility, Sharpe ratio, beta and
multi-factor exposure** — with real listed-ETF data, charts, a written
risk report and a tested codebase.

> **Data note:** bundled prices are real adjusted-close series downloaded
> from Yahoo Finance for SPY, QQQ, XLF, XLE, TLT, GLD and EEM
> (18 Dec 2023–16 Dec 2026; see `data/data_metadata.json`). A seeded
> simulated dataset remains only as an offline fallback. This project is
> for research and education, not investment advice.

![Growth of 1 unit invested and drawdown](outputs/charts/equity_drawdown.png)

## Key results (real ETF sample, 751 return observations)

Sample portfolio (daily-rebalanced fixed weights):

| Ticker | Instrument | Weight |
|---|---|---:|
| SPY | SPDR S&P 500 ETF Trust | 30% |
| QQQ | Invesco QQQ Trust (Nasdaq-100) | 20% |
| XLF | Financial Select Sector SPDR Fund | 10% |
| XLE | Energy Select Sector SPDR Fund | 5% |
| TLT | iShares 20+ Year Treasury Bond ETF | 15% |
| GLD | SPDR Gold Shares | 10% |
| EEM | iShares MSCI Emerging Markets ETF | 10% |

| Metric | Value |
|---|---:|
| Annualised return | 13.85% |
| Annualised volatility | 13.28% |
| Sharpe ratio (2% risk-free) | 0.89 |
| Maximum drawdown | −13.89% |
| Beta vs SPY (market proxy) | 0.79 |
| Historical VaR 95% / 99% (1-day) | 1.26% / 2.37% |
| Historical ES 95% / 99% (1-day) | 1.92% / 3.29% |
| Parametric (Gaussian) VaR 95% / 99% | 1.32% / 1.89% |
| Parametric (Gaussian) ES 95% / 99% | 1.67% / 2.17% |
| Factor betas (MKT / SMB / HML / MOM) | 0.78 / 0.06 / 0.03 / 0.08 |
| Factor-model R² | 0.93 |

Worst stress scenario: **equity crash (−20% market) → −16.50%** portfolio P&L,
followed by stagflation (−12.12%) and a liquidity squeeze (−11.29%). The
TLT/GLD allocation dampens, but does not eliminate, equity beta — exactly
the trade-off the dashboard is built to quantify. Historical 99% ES (3.29%)
is materially above Gaussian ES (2.17%), illustrating fat tails in the real
ETF sample.

![Return distribution with VaR and Expected Shortfall](outputs/charts/return_distribution_var_es.png)
![Stress-test scenario P&L](outputs/charts/stress_tests.png)

## Methodology

- **Returns:** simple daily returns; portfolio return is the fixed-weight
  (daily-rebalanced) weighted sum of asset returns. Annualisation uses 252
  trading days.
- **Historical VaR/ES:** empirical quantiles of the return distribution;
  ES is the average loss beyond VaR. Reported as positive loss numbers.
- **Parametric VaR/ES:** Gaussian variance–covariance method,
  VaR = −(μ − z·σ), ES = −μ + σ·φ(z)/(1−α). Comparing the two methods shows
  how much tail risk the normality assumption hides.
- **Drawdown:** peak-to-trough decline of cumulative wealth.
- **Beta:** Cov(portfolio, market) / Var(market).
- **Factor exposure:** OLS regression of portfolio returns on four factors
  (MKT, SMB, HML, MOM), reporting alpha, betas, R² and residual volatility.
- **Stress tests:** two complementary views — (1) factor shocks applied to
  estimated betas, P&L = Σ βᵢ·shockᵢ; (2) direct asset-level repricing,
  P&L = Σ wᵢ·shockᵢ. Nine scenarios: equity crash, rates shock, stagflation,
  liquidity squeeze, risk-on rally, tech correction, banking stress, energy
  spike and flight to quality.
- **Market data:** daily adjusted-close prices for the seven real ETFs above,
  downloaded from Yahoo Finance without an API key. Factor proxies are
  transparent ETF spreads: MKT = SPY, SMB = IWM − SPY, HML = IWD − IWF and
  MOM = MTUM − SPY. These are investable proxies, not Fama–French factor
  returns. `scripts/download_real_data.py` refreshes the CSVs and metadata;
  `scripts/generate_sample_data.py` creates a clearly labelled simulated
  fallback with the same tickers if market data are unavailable.

## Charts

Generated in `outputs/charts/`:

- `equity_drawdown.png` — growth of 1 unit vs benchmark + drawdown
- `rolling_volatility.png` — rolling 63-day annualised volatility
- `return_distribution_var_es.png` — return histogram with VaR/ES lines
- `factor_exposure.png` — OLS factor betas
- `stress_tests.png` — scenario P&L ranking
- `correlation_heatmap.png` — asset return correlations

![Factor exposures](outputs/charts/factor_exposure.png)
![Asset correlations](outputs/charts/correlation_heatmap.png)

## Quick start

```bash
git clone <repository-url>
cd portfolio-risk-dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m portfolio_risk_dashboard   # run the full pipeline
python -m pytest -q                  # run the test suite (9 tests)
```

Outputs are written to `outputs/`: `metrics.json`, `metrics.csv`,
`stress_tests.csv`, `report.md` and `charts/*.png`.

Refresh the real ETF prices and factor proxies (Yahoo Finance, no API key):

```bash
python scripts/download_real_data.py
```

Or regenerate the simulated fallback sample with the same real tickers:

```bash
python scripts/generate_sample_data.py
```

## Using your own data

Replace the CSVs in `data/` keeping the same format:

- `sample_prices.csv` — `date` plus one price column per asset
- `sample_factors.csv` — `date` plus factor return columns (MKT, SMB, HML, MOM)
- `weights.csv` — `asset,weight` rows (weights are normalised automatically)

Then re-run `python -m portfolio_risk_dashboard`.

## Project structure

```text
portfolio-risk-dashboard/
├── portfolio_risk_dashboard/
│   ├── __init__.py      # public API
│   ├── __main__.py      # CLI: python -m portfolio_risk_dashboard
│   ├── data.py          # real tickers, simulated fallback + CSV loaders
│   ├── metrics.py       # VaR, ES, drawdown, Sharpe, beta, factor OLS
│   ├── stress.py        # factor-shock and asset-shock scenarios
│   ├── charts.py        # matplotlib charts (PNG)
│   └── dashboard.py     # end-to-end pipeline + report writer
├── data/                # sample_prices.csv, sample_factors.csv, weights.csv
├── scripts/             # download_real_data.py, generate_sample_data.py
├── tests/               # pytest suite (metrics, stress, pipeline)
├── outputs/             # generated metrics, report and charts
├── requirements.txt
└── pyproject.toml
```

## Limitations & next steps

- Yahoo Finance adjusted closes are a convenient public source, not a
  substitute for institutional market data; factor proxies are ETF spreads,
  not official Fama–French factors. Past risk estimates do not predict
  future losses.
- Fixed weights imply daily rebalancing; no transaction costs or slippage.
- Gaussian parametric VaR understates fat tails — hence the historical
  comparison. Natural extensions: Monte Carlo / filtered historical
  simulation, GARCH volatility, component & marginal VaR, liquidity horizons
  (multi-day VaR scaling), and official factor/market-data feeds.

## Skills demonstrated

Python (NumPy, pandas, matplotlib) · market risk (VaR, Expected Shortfall,
stress testing) · factor models & OLS regression · portfolio analytics ·
unit testing with pytest · reproducible research workflow.

## License

MIT — see [LICENSE](LICENSE).
