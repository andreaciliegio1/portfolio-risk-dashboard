"""Core portfolio risk metrics.

Conventions
-----------
* Returns are simple daily returns unless stated otherwise.
* VaR and Expected Shortfall are reported as positive loss numbers
  (e.g. 0.023 means a 2.3% loss).
* Annualisation assumes 252 trading days.
"""
from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np
import pandas as pd

TRADING_DAYS = 252
_NORM = NormalDist()


def _clean(returns: pd.Series) -> pd.Series:
    r = pd.Series(returns, dtype=float).dropna()
    if r.empty:
        raise ValueError("returns series is empty")
    return r


def portfolio_returns(asset_returns: pd.DataFrame, weights: pd.Series) -> pd.Series:
    """Weighted portfolio return series (weights are normalised to sum to 1)."""
    w = weights.reindex(asset_returns.columns).astype(float)
    if w.isna().any():
        raise ValueError(f"missing weights for {list(w[w.isna()].index)}")
    if w.sum() == 0:
        raise ValueError("weights must not sum to zero")
    w = w / w.sum()
    return asset_returns.mul(w, axis=1).sum(axis=1).rename("portfolio")


def annualised_return(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    r = _clean(returns)
    growth = float((1.0 + r).prod())
    return growth ** (periods / len(r)) - 1.0


def annualised_volatility(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    return float(_clean(returns).std(ddof=1) * math.sqrt(periods))


def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0,
                 periods: int = TRADING_DAYS) -> float:
    r = _clean(returns)
    excess = r - risk_free_rate / periods
    vol = excess.std(ddof=1)
    if vol == 0 or pd.isna(vol):
        return float("nan")
    return float(excess.mean() / vol * math.sqrt(periods))


def drawdown_series(returns: pd.Series) -> pd.Series:
    r = _clean(returns)
    wealth = (1.0 + r).cumprod()
    return (wealth / wealth.cummax() - 1.0).rename("drawdown")


def max_drawdown(returns: pd.Series) -> float:
    """Maximum drawdown as a negative number (e.g. -0.18 = -18%)."""
    return float(drawdown_series(returns).min())


def beta(asset: pd.Series, benchmark: pd.Series) -> float:
    df = pd.concat([asset, benchmark], axis=1).dropna()
    if len(df) < 3:
        raise ValueError("need at least 3 overlapping observations")
    var = df.iloc[:, 1].var(ddof=1)
    if var == 0:
        return float("nan")
    return float(df.iloc[:, 0].cov(df.iloc[:, 1]) / var)


def historical_var(returns: pd.Series, confidence: float = 0.95) -> float:
    if not 0 < confidence < 1:
        raise ValueError("confidence must be in (0, 1)")
    return float(-_clean(returns).quantile(1.0 - confidence))


def historical_es(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical Expected Shortfall (average loss beyond VaR), positive."""
    r = _clean(returns)
    cutoff = r.quantile(1.0 - confidence)
    tail = r[r <= cutoff]
    return float(-tail.mean()) if len(tail) else float(-cutoff)


def parametric_var(returns: pd.Series, confidence: float = 0.95) -> float:
    """Gaussian (variance-covariance) VaR, positive loss."""
    r = _clean(returns)
    z = _NORM.inv_cdf(confidence)
    return float(-(r.mean() - z * r.std(ddof=1)))


def parametric_es(returns: pd.Series, confidence: float = 0.95) -> float:
    """Gaussian Expected Shortfall, positive loss."""
    r = _clean(returns)
    z = _NORM.inv_cdf(confidence)
    pdf = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    return float(-r.mean() + r.std(ddof=1) * pdf / (1.0 - confidence))


def factor_exposure(returns: pd.Series, factors: pd.DataFrame) -> dict:
    """OLS regression of portfolio returns on factor returns.

    Returns alpha (daily), factor betas, R-squared and residual volatility
    (annualised).
    """
    df = pd.concat([returns.rename("y"), factors], axis=1).dropna()
    if len(df) <= factors.shape[1] + 1:
        raise ValueError("not enough observations for factor regression")
    y = df["y"].to_numpy(dtype=float)
    x = np.column_stack([np.ones(len(df)), df[factors.columns].to_numpy(dtype=float)])
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    fitted = x @ coef
    resid = y - fitted
    ss_res = float((resid ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return {
        "alpha_daily": float(coef[0]),
        "alpha_annualised": float((1.0 + coef[0]) ** TRADING_DAYS - 1.0),
        "betas": {name: float(b) for name, b in zip(factors.columns, coef[1:])},
        "r_squared": float(1.0 - ss_res / ss_tot) if ss_tot else float("nan"),
        "residual_volatility_annualised": float(resid.std(ddof=1) * math.sqrt(TRADING_DAYS)),
        "observations": int(len(df)),
    }


def summary_metrics(returns: pd.Series, benchmark: pd.Series | None = None,
                    risk_free_rate: float = 0.0) -> dict:
    r = _clean(returns)
    out = {
        "observations": int(len(r)),
        "annualised_return": annualised_return(r),
        "annualised_volatility": annualised_volatility(r),
        "sharpe_ratio": sharpe_ratio(r, risk_free_rate),
        "max_drawdown": max_drawdown(r),
        "best_day": float(r.max()),
        "worst_day": float(r.min()),
        "positive_days_pct": float((r > 0).mean()),
    }
    for conf in (0.95, 0.99):
        label = int(conf * 100)
        out[f"historical_var_{label}"] = historical_var(r, conf)
        out[f"historical_es_{label}"] = historical_es(r, conf)
        out[f"parametric_var_{label}"] = parametric_var(r, conf)
        out[f"parametric_es_{label}"] = parametric_es(r, conf)
    if benchmark is not None:
        out["beta_vs_benchmark"] = beta(r, benchmark)
    return out
