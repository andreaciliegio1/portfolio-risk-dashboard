import numpy as np
import pandas as pd
import pytest

from portfolio_risk_dashboard.data import generate_sample_data
from portfolio_risk_dashboard.metrics import (
    annualised_volatility, beta, factor_exposure, historical_es,
    historical_var, max_drawdown, parametric_es, parametric_var,
    portfolio_returns, sharpe_ratio, summary_metrics,
)


@pytest.fixture(scope="module")
def sample():
    prices, factors, benchmark = generate_sample_data(days=504, seed=7)
    asset_returns = prices.pct_change().dropna()
    weights = pd.Series({"SPY": .3, "QQQ": .2, "XLF": .1, "XLE": .05,
                         "TLT": .15, "GLD": .1, "EEM": .1})
    returns = portfolio_returns(asset_returns, weights)
    return returns, factors.reindex(returns.index), benchmark.reindex(returns.index)


def test_var_es_ordering(sample):
    returns, _, _ = sample
    assert 0 < historical_var(returns, .95) < historical_var(returns, .99)
    assert historical_es(returns, .95) >= historical_var(returns, .95)
    assert parametric_es(returns, .99) >= parametric_var(returns, .99) > 0


def test_drawdown_and_volatility(sample):
    returns, _, _ = sample
    assert max_drawdown(returns) <= 0
    assert annualised_volatility(returns) > 0
    assert np.isfinite(sharpe_ratio(returns))


def test_beta_of_benchmark_against_itself(sample):
    _, _, benchmark = sample
    assert beta(benchmark, benchmark) == pytest.approx(1.0)


def test_factor_exposure_recovers_market_beta(sample):
    returns, factors, _ = sample
    exposure = factor_exposure(returns, factors)
    assert set(exposure["betas"]) == {"MKT", "SMB", "HML", "MOM"}
    assert 0.4 < exposure["betas"]["MKT"] < 1.2
    assert 0 <= exposure["r_squared"] <= 1


def test_summary_metrics_keys(sample):
    returns, _, benchmark = sample
    metrics = summary_metrics(returns, benchmark)
    for key in ("annualised_return", "sharpe_ratio", "max_drawdown",
                "historical_var_99", "parametric_es_99", "beta_vs_benchmark"):
        assert key in metrics and np.isfinite(metrics[key])


def test_invalid_inputs():
    with pytest.raises(ValueError):
        historical_var(pd.Series([], dtype=float))
    with pytest.raises(ValueError):
        historical_var(pd.Series([0.01, -0.02]), confidence=1.5)
