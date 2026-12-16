"""Real-ETF sample data, simulated fallback and CSV loaders.

The bundled CSVs contain downloaded adjusted-close prices for real ETFs.
The in-memory fallback dataset is fully simulated (seeded) so the project runs
anywhere without market-data subscriptions. Asset returns are generated
from a four-factor model (MKT, SMB, HML, MOM) plus idiosyncratic noise,
which makes the factor-exposure regression economically interpretable.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ASSETS = ["SPY", "QQQ", "XLF", "XLE", "TLT", "GLD", "EEM"]
ASSET_NAMES = {
    "SPY": "SPDR S&P 500 ETF Trust",
    "QQQ": "Invesco QQQ Trust (Nasdaq-100)",
    "XLF": "Financial Select Sector SPDR Fund",
    "XLE": "Energy Select Sector SPDR Fund",
    "TLT": "iShares 20+ Year Treasury Bond ETF",
    "GLD": "SPDR Gold Shares",
    "EEM": "iShares MSCI Emerging Markets ETF",
}
FACTORS = ["MKT", "SMB", "HML", "MOM"]
DEFAULT_WEIGHTS = {"SPY": 0.30, "QQQ": 0.20, "XLF": 0.10, "XLE": 0.05,
                   "TLT": 0.15, "GLD": 0.10, "EEM": 0.10}

# True factor loadings used to simulate each asset: MKT, SMB, HML, MOM
_LOADINGS = {
    "SPY": [1.00, -0.10, -0.05, 0.05],
    "QQQ": [1.15, -0.25, -0.45, 0.30],
    "XLF": [1.10, 0.15, 0.55, -0.05],
    "XLE": [0.85, 0.10, 0.45, 0.10],
    "TLT": [-0.20, 0.00, 0.05, -0.05],
    "GLD": [-0.05, -0.05, 0.10, 0.15],
    "EEM": [1.10, 0.35, 0.20, -0.10],
}
_IDIO_VOL = {"SPY": 0.05, "QQQ": 0.10, "XLF": 0.12, "XLE": 0.18,
             "TLT": 0.08, "GLD": 0.10, "EEM": 0.13}
_DRIFT = {"SPY": 0.09, "QQQ": 0.11, "XLF": 0.08, "XLE": 0.07,
          "TLT": 0.03, "GLD": 0.05, "EEM": 0.07}


def generate_sample_data(days: int = 756, seed: int = 42,
                         start: str = "2023-01-02") -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """Return (asset prices, factor returns, benchmark returns)."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start=start, periods=days)
    # Daily factor returns: annualised vol roughly MKT 16%, SMB 9%, HML 10%, MOM 12%
    factor_vol = np.array([0.16, 0.09, 0.10, 0.12]) / np.sqrt(252)
    factor_mean = np.array([0.07, 0.01, 0.02, 0.04]) / 252
    corr = np.array([[1.0, 0.25, -0.10, -0.20],
                     [0.25, 1.0, 0.05, -0.15],
                     [-0.10, 0.05, 1.0, -0.35],
                     [-0.20, -0.15, -0.35, 1.0]])
    cov = np.outer(factor_vol, factor_vol) * corr
    factors = rng.multivariate_normal(factor_mean, cov, size=days)
    factor_df = pd.DataFrame(factors, index=dates, columns=FACTORS)

    prices = {}
    for asset in ASSETS:
        loadings = np.array(_LOADINGS[asset])
        systematic = factors @ loadings
        idio = rng.normal(0.0, _IDIO_VOL[asset] / np.sqrt(252), size=days)
        alpha = (_DRIFT[asset] - float(loadings @ (factor_mean * 252))) / 252
        returns = alpha + systematic + idio
        prices[asset] = 100.0 * np.cumprod(1.0 + returns)
    price_df = pd.DataFrame(prices, index=dates)
    benchmark = factor_df["MKT"].rename("BENCHMARK")
    return price_df, factor_df, benchmark


def load_prices(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"], index_col="date")
    return df.sort_index().astype(float)


def load_factors(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"], index_col="date")
    return df.sort_index().astype(float)


def load_weights(path: str | Path) -> pd.Series:
    df = pd.read_csv(path)
    return df.set_index("asset")["weight"].astype(float)
