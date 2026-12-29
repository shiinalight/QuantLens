import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.quant_engine.portfolio import METHODS
from app.quant_engine.portfolio_optimization import (
    max_sharpe_weights,
    min_volatility_weights,
    portfolio_sharpe,
    portfolio_volatility,
)

client = TestClient(app)

NAMES = ["SPY", "QQQ", "IWM", "TLT"]
MEAN = pd.Series([0.12, 0.15, 0.10, 0.05], index=NAMES)
COV = pd.DataFrame(
    [
        [0.040, 0.028, 0.025, 0.010],
        [0.028, 0.050, 0.030, 0.008],
        [0.025, 0.030, 0.060, 0.012],
        [0.010, 0.008, 0.012, 0.020],
    ],
    index=NAMES,
    columns=NAMES,
)
RANDOM = np.random.default_rng(0).dirichlet(np.ones(4), 5000)


def test_max_sharpe_beats_random_portfolios():
    best = portfolio_sharpe(max_sharpe_weights(MEAN, COV), MEAN, COV)
    assert best >= max(portfolio_sharpe(w, MEAN, COV) for w in RANDOM) - 1e-6


def test_min_volatility_beats_random_portfolios():
    lowest = portfolio_volatility(min_volatility_weights(MEAN, COV), COV)
    assert lowest <= min(portfolio_volatility(w, COV) for w in RANDOM) + 1e-6


def test_optimizer_endpoint_uses_market_data(market):
    body = client.get("/api/portfolio/optimizer").json()
    assert list(body["weights"]) == NAMES
    assert sum(body["weights"].values()) == pytest.approx(1, abs=0.001)


@pytest.mark.parametrize("method", METHODS)
def test_portfolio_methods(market, method):
    body = client.get(f"/api/portfolio/{method}").json()
    assert sum(item["weight"] for item in body["weights"]) == pytest.approx(100, abs=0.1)
    assert body["in_sample"] == (method != "equal_weight")
    assert body["equity"][-1]["value"] - 100 == pytest.approx(body["total_return"], abs=0.02)


def test_unknown_portfolio_method_is_rejected(market):
    assert client.get("/api/portfolio/unknown").status_code == 400
