# Portfolio Risk Report (real ETF sample data)

- Observations: 751 trading days
- Annualised return: 13.85%
- Annualised volatility: 13.28%
- Sharpe ratio: 0.89
- Maximum drawdown: -13.89%
- Beta vs market factor: 0.79
- Historical VaR 95% / 99% (1-day): 1.26% / 2.37%
- Historical ES 95% / 99% (1-day): 1.92% / 3.29%
- Parametric VaR 95% / 99% (1-day): 1.32% / 1.89%
- Parametric ES 95% / 99% (1-day): 1.67% / 2.17%
- Factor betas: MKT 0.78, SMB 0.06, HML 0.03, MOM 0.08 (R-squared 0.93)

## Stress tests (worst first)

| Scenario | Type | P&L |
|---|---|---|
| Equity crash (-20% market) | factor | -16.50% |
| Stagflation | factor | -12.12% |
| Liquidity squeeze | factor | -11.29% |
| Tech correction | asset | -9.60% |
| Banking stress | asset | -8.80% |
| Rates shock / growth sell-off | factor | -8.78% |
| Flight to quality | asset | -8.70% |
| Energy spike | asset | -2.30% |
| Risk-on rally (+12% market) | factor | 9.95% |

Charts are saved in `outputs/charts/`. Bundled prices are downloaded adjusted closes for real ETFs; see README for methodology and limitations.
