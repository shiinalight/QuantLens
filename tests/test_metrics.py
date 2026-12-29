import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.quant_engine.config import RISK_FREE_RATE
from app.quant_engine.metrics import calculate_metrics

client = TestClient(app)
DAILY_RATE = RISK_FREE_RATE / 252


@pytest.fixture
def benchmark():
    return pd.Series(np.random.default_rng(5).normal(0.0006, 0.01, 252))


def test_flat_returns_have_finite_metrics():
    for value in (0.0, DAILY_RATE):
        metrics = calculate_metrics([value] * 50, benchmark_returns=[0.01, -0.01] * 25)
        assert metrics["sharpe_ratio"] == 0
        assert metrics["sortino_ratio"] == 0
        assert all(np.isfinite(figure) for figure in metrics.values())


def test_benchmark_against_itself(benchmark):
    metrics = calculate_metrics(benchmark, benchmark)
    assert metrics["beta"] == 1
    assert metrics["jensens_alpha"] == 0
    assert metrics["tracking_error"] == 0
    assert metrics["cagr"] == metrics["total_return"]  # exactly one year of data


def test_jensens_alpha_ignores_leverage(benchmark):
    # Twice the market's excess return is more risk, not skill.
    levered = DAILY_RATE + 2 * (benchmark - DAILY_RATE)
    metrics = calculate_metrics(levered, benchmark)
    assert metrics["beta"] == 2
    assert metrics["jensens_alpha"] == pytest.approx(0, abs=0.01)
    # A constant extra return on top is alpha.
    metrics = calculate_metrics(levered + 0.05 / 252, benchmark)
    assert metrics["jensens_alpha"] == pytest.approx(5, abs=0.01)


def test_sharpe_uses_the_risk_free_rate(benchmark):
    expected = (benchmark.mean() * 252 - RISK_FREE_RATE) / (benchmark.std() * np.sqrt(252))
    assert calculate_metrics(benchmark)["sharpe_ratio"] == pytest.approx(expected, abs=0.01)


def test_first_day_loss_counts_as_drawdown():
    assert calculate_metrics([-0.1, 0.01, 0.01])["max_drawdown"] == -10


def test_dashboard_and_strategy_benchmark_use_the_same_sharpe(market, prices):
    body = client.get("/api/market/SPY").json()
    window = prices["SPY"]["2025-06-30":].pct_change().dropna()
    assert body["sharpe_ratio"] == calculate_metrics(window)["sharpe_ratio"]
