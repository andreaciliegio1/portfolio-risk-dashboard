"""CLI entry point: python -m portfolio_risk_dashboard"""
from .dashboard import run_dashboard


def main() -> None:
    result = run_dashboard()
    m = result["metrics"]
    print("Portfolio Risk Dashboard — real ETF sample data (SPY/QQQ/XLF/XLE/TLT/GLD/EEM)")
    print(f"  Annualised return      {m['annualised_return']:.2%}")
    print(f"  Annualised volatility  {m['annualised_volatility']:.2%}")
    print(f"  Sharpe ratio           {m['sharpe_ratio']:.2f}")
    print(f"  Max drawdown           {m['max_drawdown']:.2%}")
    print(f"  Historical VaR 99%     {m['historical_var_99']:.2%}")
    print(f"  Historical ES 99%      {m['historical_es_99']:.2%}")
    print(f"Outputs written to {result['output_dir']}")


if __name__ == "__main__":
    main()
