"""Matplotlib charts for the risk dashboard (saved as PNG)."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .metrics import drawdown_series, historical_es, historical_var

plt.rcParams.update({
    "figure.figsize": (10, 5),
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _save(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def equity_and_drawdown(returns: pd.Series, benchmark: pd.Series, path: Path) -> Path:
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True,
                                   gridspec_kw={"height_ratios": [2, 1]})
    (1 + returns).cumprod().plot(ax=ax1, label="Portfolio", color="#1f4e79")
    (1 + benchmark).cumprod().plot(ax=ax1, label="Benchmark (market factor)",
                                   color="#999999", linestyle="--")
    ax1.set_title("Growth of 1 unit invested")
    ax1.legend()
    dd = drawdown_series(returns) * 100
    dd.plot(ax=ax2, color="#c0392b")
    ax2.fill_between(dd.index, dd, 0, color="#c0392b", alpha=0.25)
    ax2.set_ylabel("Drawdown (%)")
    return _save(fig, path)


def rolling_volatility(returns: pd.Series, path: Path, window: int = 63) -> Path:
    fig, ax = plt.subplots()
    (returns.rolling(window).std() * (252 ** 0.5) * 100).plot(ax=ax, color="#1f4e79")
    ax.set_title(f"Rolling {window}-day annualised volatility (%)")
    ax.set_ylabel("%")
    return _save(fig, path)


def return_distribution(returns: pd.Series, path: Path) -> Path:
    fig, ax = plt.subplots()
    (returns * 100).hist(ax=ax, bins=60, color="#1f4e79", alpha=0.75)
    for conf, style in ((0.95, "-"), (0.99, "--")):
        var = historical_var(returns, conf) * 100
        es = historical_es(returns, conf) * 100
        ax.axvline(-var, color="#c0392b", linestyle=style,
                   label=f"VaR {int(conf*100)}% = {var:.2f}%")
        ax.axvline(-es, color="#7d3c98", linestyle=style,
                   label=f"ES {int(conf*100)}% = {es:.2f}%")
    ax.set_title("Daily portfolio return distribution with VaR / Expected Shortfall")
    ax.set_xlabel("Daily return (%)")
    ax.legend()
    return _save(fig, path)


def factor_exposure_chart(betas: dict[str, float], path: Path) -> Path:
    fig, ax = plt.subplots()
    series = pd.Series(betas)
    colors = ["#1f4e79" if v >= 0 else "#c0392b" for v in series]
    series.plot.bar(ax=ax, color=colors)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Portfolio factor exposures (OLS betas)")
    ax.set_ylabel("Beta")
    return _save(fig, path)


def stress_chart(stress: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10, 6))
    data = stress.sort_values("pnl_pct")
    colors = ["#c0392b" if v < 0 else "#1e8449" for v in data["pnl_pct"]]
    ax.barh(data["scenario"], data["pnl_pct"] * 100, color=colors)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_title("Stress-test scenario P&L (% of portfolio value)")
    ax.set_xlabel("P&L (%)")
    return _save(fig, path)


def correlation_heatmap(asset_returns: pd.DataFrame, path: Path) -> Path:
    corr = asset_returns.corr()
    fig, ax = plt.subplots(figsize=(7, 6))
    image = ax.imshow(corr, cmap="RdYlGn", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="left")
    ax.set_yticks(range(len(corr)), corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=9)
    ax.set_title("Asset return correlations")
    fig.colorbar(image, ax=ax, shrink=0.85)
    return _save(fig, path)
