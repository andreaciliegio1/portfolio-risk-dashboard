"""End-to-end pipeline: data -> metrics -> stress tests -> charts -> report."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import charts
from .data import DEFAULT_WEIGHTS, generate_sample_data, load_factors, load_prices, load_weights
from .metrics import factor_exposure, portfolio_returns, summary_metrics
from .stress import run_stress_tests

ROOT = Path(__file__).resolve().parents[1]


def run_dashboard(data_dir: Path | None = None, output_dir: Path | None = None,
                  risk_free_rate: float = 0.02) -> dict:
    data_dir = Path(data_dir) if data_dir else ROOT / "data"
    output_dir = Path(output_dir) if output_dir else ROOT / "outputs"
    chart_dir = output_dir / "charts"
    output_dir.mkdir(parents=True, exist_ok=True)

    prices_path = data_dir / "sample_prices.csv"
    if prices_path.exists():
        prices = load_prices(prices_path)
        factors = load_factors(data_dir / "sample_factors.csv")
        weights = load_weights(data_dir / "weights.csv")
        benchmark = factors["MKT"].rename("BENCHMARK")
    else:  # fall back to in-memory simulated data
        prices, factors, benchmark = generate_sample_data()
        weights = pd.Series(DEFAULT_WEIGHTS)

    asset_returns = prices.pct_change().dropna()
    returns = portfolio_returns(asset_returns, weights)
    benchmark = benchmark.reindex(returns.index).dropna()
    returns = returns.reindex(benchmark.index)

    metrics = summary_metrics(returns, benchmark, risk_free_rate=risk_free_rate)
    exposure = factor_exposure(returns, factors.reindex(returns.index))
    stress = run_stress_tests(exposure["betas"], weights)

    chart_paths = [
        charts.equity_and_drawdown(returns, benchmark, chart_dir / "equity_drawdown.png"),
        charts.rolling_volatility(returns, chart_dir / "rolling_volatility.png"),
        charts.return_distribution(returns, chart_dir / "return_distribution_var_es.png"),
        charts.factor_exposure_chart(exposure["betas"], chart_dir / "factor_exposure.png"),
        charts.stress_chart(stress, chart_dir / "stress_tests.png"),
        charts.correlation_heatmap(asset_returns, chart_dir / "correlation_heatmap.png"),
    ]

    result = {"metrics": metrics, "factor_exposure": exposure,
              "weights": (weights / weights.sum()).to_dict()}
    (output_dir / "metrics.json").write_text(json.dumps(result, indent=2))
    stress.to_csv(output_dir / "stress_tests.csv", index=False)
    pd.Series(metrics).to_csv(output_dir / "metrics.csv", header=["value"])
    (output_dir / "report.md").write_text(_report(metrics, exposure, stress))
    result["stress_tests"] = stress.to_dict("records")
    result["charts"] = [str(p) for p in chart_paths]
    result["output_dir"] = str(output_dir)
    return result


def _pct(x: float) -> str:
    return f"{x:.2%}"


def _report(metrics: dict, exposure: dict, stress: pd.DataFrame) -> str:
    betas = ", ".join(f"{k} {v:.2f}" for k, v in exposure["betas"].items())
    lines = [
        "# Portfolio Risk Report (real ETF sample data)",
        "",
        f"- Observations: {metrics['observations']} trading days",
        f"- Annualised return: {_pct(metrics['annualised_return'])}",
        f"- Annualised volatility: {_pct(metrics['annualised_volatility'])}",
        f"- Sharpe ratio: {metrics['sharpe_ratio']:.2f}",
        f"- Maximum drawdown: {_pct(metrics['max_drawdown'])}",
        f"- Beta vs market factor: {metrics['beta_vs_benchmark']:.2f}",
        f"- Historical VaR 95% / 99% (1-day): {_pct(metrics['historical_var_95'])} / {_pct(metrics['historical_var_99'])}",
        f"- Historical ES 95% / 99% (1-day): {_pct(metrics['historical_es_95'])} / {_pct(metrics['historical_es_99'])}",
        f"- Parametric VaR 95% / 99% (1-day): {_pct(metrics['parametric_var_95'])} / {_pct(metrics['parametric_var_99'])}",
        f"- Parametric ES 95% / 99% (1-day): {_pct(metrics['parametric_es_95'])} / {_pct(metrics['parametric_es_99'])}",
        f"- Factor betas: {betas} (R-squared {exposure['r_squared']:.2f})",
        "",
        "## Stress tests (worst first)",
        "",
        "| Scenario | Type | P&L |",
        "|---|---|---|",
    ]
    for row in stress.itertuples():
        lines.append(f"| {row.scenario} | {row.type} | {_pct(row.pnl_pct)} |")
    lines += ["", "Charts are saved in `outputs/charts/`. "
              "Bundled prices are downloaded adjusted closes for real ETFs; see README for methodology and limitations."]
    return "\n".join(lines) + "\n"
