import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "backend"))

from app.quant_engine import alpha_executor, analytics


def make_prices(returns, dates):
    closes = 100 * np.cumprod(1 + np.asarray(returns))
    return [
        {"date": day.strftime("%Y-%m-%d"), "close": float(close), "volume": 1}
        for day, close in zip(dates, closes)
    ]


@pytest.fixture
def market(monkeypatch):
    """SPY, a stock that moves twice as much, and an asset that trades every day."""
    days = pd.bdate_range("2025-01-01", periods=252)
    spy = np.random.default_rng(1).normal(0.0005, 0.01, 252)
    calendar = pd.date_range(days[0], days[-1])
    daily = np.random.default_rng(2).normal(0, 0.03, len(calendar))
    data = {
        "SPY": make_prices(spy, days),
        "DOUBLE": make_prices(2 * spy, days),
        "BTC-USD": make_prices(daily, calendar),
    }
    fetch = lambda ticker="SPY", period="1y": data[ticker]
    monkeypatch.setattr(analytics, "fetch_price_history", fetch)
    monkeypatch.setattr(alpha_executor, "fetch_price_history", fetch)
