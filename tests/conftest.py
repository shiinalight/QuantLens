import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "backend"))

from app.quant_engine import market_data

DAYS = pd.bdate_range(end="2026-06-30", periods=520, name="Date")
CALENDAR = pd.date_range(DAYS[0], DAYS[-1], name="Date")


def series(returns, dates):
    return pd.Series(100 * np.cumprod(1 + np.asarray(returns)), index=dates)


@pytest.fixture
def prices():
    """Two years of made-up prices. DOUBLE moves twice as much as SPY."""
    rng = np.random.default_rng(1)
    spy = rng.normal(0.0005, 0.01, len(DAYS))
    names = {
        name: series(0.8 * spy + rng.normal(0.0002, 0.01, len(DAYS)), DAYS)
        for name in ["QQQ", "IWM", "TLT", "AAPL", "MSFT", "NVDA", "TSLA"]
    }
    return {
        "SPY": series(spy, DAYS),
        "DOUBLE": series(2 * spy, DAYS),
        "BTC-USD": series(rng.normal(0, 0.03, len(CALENDAR)), CALENDAR),
        **names,
    }


@pytest.fixture
def market(monkeypatch, prices):
    """Replace the Yahoo download with the made-up prices and count the calls."""
    calls = []

    def download(tickers, **kwargs):
        calls.append(tickers)
        names = [tickers] if isinstance(tickers, str) else tickers
        known = [name for name in names if name in prices]
        if not known:
            return pd.DataFrame()
        close = pd.DataFrame({name: prices[name] for name in known})
        return pd.concat({"Close": close, "Volume": close * 0 + 1000}, axis=1)

    monkeypatch.setattr(market_data.yf, "download", download)
    monkeypatch.setattr(market_data, "_cache", {})
    return calls
