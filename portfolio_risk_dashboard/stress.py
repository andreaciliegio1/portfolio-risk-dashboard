"""Deterministic stress-test scenarios.

Two complementary views are provided:

1. Factor shocks: scenario P&L = sum(beta_i * shock_i), using the
   portfolio factor exposures estimated by OLS.
2. Asset shocks: scenario P&L = sum(weight_i * shock_i), a direct
   repricing of each holding.
"""
from __future__ import annotations

import pandas as pd

FACTOR_SCENARIOS: dict[str, dict[str, float]] = {
    "Equity crash (-20% market)": {"MKT": -0.20, "SMB": -0.05, "HML": 0.02, "MOM": -0.08},
    "Rates shock / growth sell-off": {"MKT": -0.10, "SMB": -0.03, "HML": 0.06, "MOM": -0.12},
    "Risk-on rally (+12% market)": {"MKT": 0.12, "SMB": 0.04, "HML": -0.02, "MOM": 0.05},
    "Stagflation": {"MKT": -0.15, "SMB": -0.06, "HML": 0.08, "MOM": -0.04},
    "Liquidity squeeze": {"MKT": -0.12, "SMB": -0.10, "HML": -0.03, "MOM": -0.15},
}

ASSET_SCENARIOS: dict[str, dict[str, float]] = {
    "Tech correction": {"QQQ": -0.25, "SPY": -0.12, "EEM": -0.10},
    "Banking stress": {"XLF": -0.30, "SPY": -0.10, "QQQ": -0.08, "EEM": -0.12},
    "Energy spike": {"XLE": 0.30, "SPY": -0.06, "QQQ": -0.08, "XLF": -0.04},
    "Flight to quality": {"GLD": 0.12, "TLT": 0.08, "SPY": -0.15, "QQQ": -0.18, "XLF": -0.12, "EEM": -0.18},
}


def factor_stress(betas: dict[str, float],
                  scenarios: dict[str, dict[str, float]] | None = None) -> pd.DataFrame:
    scenarios = scenarios or FACTOR_SCENARIOS
    rows = []
    for name, shocks in scenarios.items():
        pnl = sum(betas.get(f, 0.0) * s for f, s in shocks.items())
        rows.append({"scenario": name, "type": "factor", "pnl_pct": pnl})
    return pd.DataFrame(rows).sort_values("pnl_pct").reset_index(drop=True)


def asset_stress(weights: pd.Series,
                 scenarios: dict[str, dict[str, float]] | None = None) -> pd.DataFrame:
    scenarios = scenarios or ASSET_SCENARIOS
    w = weights / weights.sum()
    rows = []
    for name, shocks in scenarios.items():
        pnl = sum(float(w.get(a, 0.0)) * s for a, s in shocks.items())
        rows.append({"scenario": name, "type": "asset", "pnl_pct": pnl})
    return pd.DataFrame(rows).sort_values("pnl_pct").reset_index(drop=True)


def run_stress_tests(betas: dict[str, float], weights: pd.Series) -> pd.DataFrame:
    return pd.concat([factor_stress(betas), asset_stress(weights)],
                     ignore_index=True).sort_values("pnl_pct").reset_index(drop=True)
