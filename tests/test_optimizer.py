import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.quant_engine import optimizer_service
from app.quant_engine.portfolio_optimization import optimize_max_sharpe

client = TestClient(app)


def test_max_sharpe_beats_random_portfolios():
    names = ["SPY", "QQQ", "IWM", "TLT"]
    mean = pd.Series([0.12, 0.15, 0.10, 0.05], index=names)
    cov = pd.DataFrame(
        [
            [0.040, 0.028, 0.025, 0.010],
            [0.028, 0.050, 0.030, 0.008],
            [0.025, 0.030, 0.060, 0.012],
            [0.010, 0.008, 0.012, 0.020],
        ],
        index=names,
        columns=names,
    )
    result = optimize_max_sharpe(mean, cov)
    assert sum(result["weights"].values()) == pytest.approx(1, abs=0.001)

    weights = np.random.default_rng(0).dirichlet(np.ones(4), 5000)
    volatility = np.sqrt(np.einsum("ij,jk,ik->i", weights, cov.values, weights))
    best_random = ((weights @ mean.values - 0.04) / volatility).max()
    assert result["sharpe_ratio"] >= round(best_random, 2)


def test_optimizer_endpoint_uses_market_data(monkeypatch):
    days = pd.bdate_range("2025-01-01", periods=252)
    returns = np.random.default_rng(3).normal(0.0005, 0.01, (252, 4))
    close = pd.DataFrame(
        100 * np.cumprod(1 + returns, axis=0), index=days, columns=["IWM", "QQQ", "SPY", "TLT"]
    )
    monkeypatch.setattr(
        optimizer_service.yf, "download", lambda *a, **k: pd.concat({"Close": close}, axis=1)
    )
    body = client.get("/api/portfolio/optimizer").json()
    assert list(body["weights"]) == ["SPY", "QQQ", "IWM", "TLT"]
    assert sum(body["weights"].values()) == pytest.approx(1, abs=0.001)
