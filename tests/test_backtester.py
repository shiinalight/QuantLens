import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.quant_engine import strategies
from app.quant_engine.backtester import run_backtest

client = TestClient(app)
NAMES = ["ma-crossover", "mean-reversion", "momentum", "rising-volatility"]
RULES = [
    strategies.moving_average_crossover,
    strategies.mean_reversion,
    strategies.momentum,
    strategies.rising_volatility,
]


@pytest.fixture
def history(prices):
    spy = prices["SPY"]
    return pd.DataFrame({"date": spy.index.strftime("%Y-%m-%d"), "close": spy.to_numpy()})


def backtest(history, signal, cost=0.0):
    return run_backtest(history, signal, "SPY", "1Y", cost)


def test_always_invested_equals_buy_and_hold(history):
    result = backtest(history, pd.Series(True, index=history.index))
    assert result["total_return"] == result["benchmark_return"]
    assert result["beta"] == 1 and result["jensens_alpha"] == 0


def test_never_invested_earns_the_risk_free_rate(history):
    result = backtest(history, pd.Series(False, index=history.index))
    assert result["total_return"] == pytest.approx(4.1, abs=0.2)
    assert result["sharpe_ratio"] == 0


def test_costs_are_charged_per_trade(history):
    signal = pd.Series(np.arange(len(history)) % 2 == 0)
    free, costly = backtest(history, signal), backtest(history, signal, cost=0.001)
    trades = len(free["equity"]) - 1
    assert free["turnover"] == pytest.approx(25200, rel=0.02)
    ratio = (100 + costly["total_return"]) / (100 + free["total_return"])
    assert ratio == pytest.approx(0.999**trades, abs=0.002)


@pytest.mark.parametrize("rule", RULES)
def test_rules_do_not_use_future_prices(history, rule):
    close = history["close"]
    changed = close.copy()
    changed.iloc[401:] *= np.linspace(2, 5, len(close) - 401)
    pd.testing.assert_series_equal(rule(close)[:401], rule(changed)[:401])


@pytest.mark.parametrize("name", NAMES)
def test_strategies_follow_the_timeframe(market, name):
    for timeframe, days in (("1M", 22), ("1Y", 262)):
        body = client.get(f"/api/strategy/{name}/SPY?timeframe={timeframe}").json()
        price = client.get(f"/api/market/SPY?timeframe={timeframe}").json()
        assert len(body["equity"]) == pytest.approx(days, abs=3)
        assert body["benchmark_return"] == price["total_return"]


def test_moving_averages_are_ready_on_the_first_day(market):
    body = client.get("/api/strategy/ma-crossover/SPY?timeframe=1M").json()
    assert body["signal"][0]["ma_long"] is not None


def test_bad_strategy_input_is_rejected(market):
    assert client.get("/api/strategy/unknown/SPY").status_code == 404
    assert client.get("/api/strategy/ma-crossover/SPY?short_window=0").status_code == 422
