"""Portfolio Risk Dashboard by Andrea Ciliegio."""
from .dashboard import run_dashboard
from .metrics import (
    annualised_return, annualised_volatility, beta, drawdown_series,
    factor_exposure, historical_es, historical_var, max_drawdown,
    parametric_es, parametric_var, portfolio_returns, sharpe_ratio,
    summary_metrics,
)
from .stress import run_stress_tests

__version__ = "1.0.0"
__all__ = [
    "run_dashboard", "run_stress_tests", "portfolio_returns", "summary_metrics",
    "annualised_return", "annualised_volatility", "sharpe_ratio",
    "drawdown_series", "max_drawdown", "beta", "historical_var",
    "historical_es", "parametric_var", "parametric_es", "factor_exposure",
]
