"""Regenerate the simulated sample CSVs in data/ (seeded, reproducible)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from portfolio_risk_dashboard.data import DEFAULT_WEIGHTS, generate_sample_data

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    prices, factors, _ = generate_sample_data()
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    prices.rename_axis("date").round(4).to_csv(data / "sample_prices.csv")
    factors.rename_axis("date").round(6).to_csv(data / "sample_factors.csv")
    pd.DataFrame({"asset": list(DEFAULT_WEIGHTS),
                  "weight": list(DEFAULT_WEIGHTS.values())}).to_csv(
        data / "weights.csv", index=False)
    print(f"Wrote sample data to {data} ({len(prices)} rows)")


if __name__ == "__main__":
    main()
