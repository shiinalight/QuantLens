import numpy as np

from app.quant_engine.metrics import calculate_metrics


def test_strategy_that_never_trades_has_finite_metrics():
    metrics = calculate_metrics([0.0] * 50, benchmark_returns=[0.01, -0.01] * 25)
    assert metrics["sortino_ratio"] == 0
    assert all(np.isfinite(value) for value in metrics.values())
