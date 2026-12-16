import json

import pandas as pd
import pytest

from portfolio_risk_dashboard.dashboard import run_dashboard
from portfolio_risk_dashboard.stress import asset_stress, factor_stress, run_stress_tests


def test_factor_stress_sign():
    betas = {"MKT": 0.8, "SMB": 0.1, "HML": 0.0, "MOM": 0.1}
    result = factor_stress(betas, {"Crash": {"MKT": -0.20}, "Rally": {"MKT": 0.10}})
    pnl = dict(zip(result["scenario"], result["pnl_pct"]))
    assert pnl["Crash"] == pytest.approx(-0.16)
    assert pnl["Rally"] == pytest.approx(0.08)


def test_asset_stress_weights_normalised():
    weights = pd.Series({"QQQ": 3.0, "TLT": 1.0})
    result = asset_stress(weights, {"Tech down": {"QQQ": -0.20}})
    assert result.loc[0, "pnl_pct"] == pytest.approx(-0.15)


def test_pipeline_writes_outputs(tmp_path):
    result = run_dashboard(output_dir=tmp_path)
    assert (tmp_path / "metrics.json").exists()
    assert (tmp_path / "stress_tests.csv").exists()
    assert (tmp_path / "report.md").exists()
    assert len(result["charts"]) == 6
    assert all(pd.io.common.file_exists(p) for p in result["charts"])
    saved = json.loads((tmp_path / "metrics.json").read_text())
    assert saved["metrics"]["observations"] > 500
    assert len(run_stress_tests(result["factor_exposure"]["betas"],
                                pd.Series(result["weights"]))) == 9
