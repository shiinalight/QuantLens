import threading
import time

import numpy as np
import pandas as pd
import yfinance as yf

from app.quant_engine.config import periods_per_year

CACHE_SECONDS = 600

TIMEFRAME_MONTHS = {"1M": 1, "3M": 3, "6M": 6, "1Y": 12, "3Y": 36, "5Y": 60}

# More history than the timeframe itself, so that rolling windows of up to a
# year are already filled on the first day that is shown.
DOWNLOAD_PERIODS = {"3Y": "5y", "5Y": "10y"}
DEFAULT_PERIOD = "2y"

_cache = {}
_cache_lock = threading.Lock()


class MarketDataError(ValueError):
    """The data provider returned no usable prices."""


def download_prices(tickers, period: str) -> pd.DataFrame:
    """Download daily prices, reusing any result from the last ten minutes."""
    key = (tickers if isinstance(tickers, str) else tuple(tickers), period)

    with _cache_lock:
        cached = _cache.get(key)
        if cached and time.monotonic() - cached[0] < CACHE_SECONDS:
            return cached[1].copy()

        data = yf.download(
            tickers if isinstance(tickers, str) else list(tickers),
            period=period,
            auto_adjust=True,
            progress=False,
        )
        if data is None or data.empty:
            raise MarketDataError(f"No price data found for {tickers}")

        # Yahoo sometimes skips a ticker. Do not keep such a partial answer.
        if not pd.DataFrame(data["Close"]).isna().all().any():
            _cache[key] = (time.monotonic(), data)
        return data.copy()


def fetch_price_history(ticker: str, period: str) -> pd.DataFrame:
    """Daily date, close and volume for one ticker."""
    data = download_prices(ticker, period)

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.dropna(subset=["Close"])
    return pd.DataFrame(
        {
            "date": data.index.strftime("%Y-%m-%d"),
            "close": data["Close"].astype(float).to_numpy(),
            "volume": data["Volume"].fillna(0).astype(int).to_numpy(),
        }
    )


def in_timeframe(dates, timeframe: str) -> np.ndarray:
    """True for the dates inside the timeframe, counted back from the last date."""
    dates = pd.DatetimeIndex(dates)
    months = TIMEFRAME_MONTHS.get(timeframe.upper(), 12)
    return np.asarray(dates >= dates[-1] - pd.DateOffset(months=months))


def load_history(ticker: str, timeframe: str) -> pd.DataFrame:
    """Prices for the timeframe plus the earlier days that indicators need."""
    period = DOWNLOAD_PERIODS.get(timeframe.upper(), DEFAULT_PERIOD)
    return fetch_price_history(ticker, period)


def load_prices(ticker: str, timeframe: str) -> pd.DataFrame:
    """Prices for exactly the selected timeframe."""
    history = load_history(ticker, timeframe)
    return history[in_timeframe(history["date"], timeframe)].reset_index(drop=True)


def load_closes(tickers: list[str], timeframe: str = "1Y") -> pd.DataFrame:
    """Closing prices of several tickers, on days when all of them traded."""
    period = DOWNLOAD_PERIODS.get(timeframe.upper(), DEFAULT_PERIOD)
    closes = download_prices(tickers, period)["Close"][list(tickers)].dropna()
    if len(closes) < 3:
        raise MarketDataError(f"Not enough price data for {tickers}")
    return closes[in_timeframe(closes.index, timeframe)]


def build_market_payload(ticker: str = "SPY", timeframe: str = "1Y"):
    df = load_prices(ticker, timeframe)
    annual = periods_per_year(ticker)

    df["returns"] = df["close"].pct_change()
    df["equity"] = df["close"] / df["close"].iloc[0] * 100
    df["drawdown"] = (df["equity"] / df["equity"].cummax() - 1) * 100

    df["month"] = pd.to_datetime(df["date"]).dt.strftime("%b %y")
    # Compound the daily returns, so the move from the last close of one month
    # to the first close of the next is counted too.
    monthly_returns = (
        (1 + df["returns"].fillna(0)).groupby(df["month"], sort=False).prod() - 1
    ) * 100

    daily_volatility = df["returns"].std()
    sharpe_ratio = (
        df["returns"].mean() / daily_volatility * np.sqrt(annual)
        if daily_volatility > 0
        else 0
    )

    return {
        "ticker": ticker,
        "timeframe": timeframe.upper(),
        "price": round(float(df["close"].iloc[-1]), 2),
        "total_return": round(float(df["equity"].iloc[-1] - 100), 2),
        "volatility": round(float(daily_volatility * np.sqrt(annual) * 100), 2),
        "sharpe_ratio": round(float(sharpe_ratio), 2),
        "max_drawdown": round(float(df["drawdown"].min()), 2),
        "monthly": [
            {"month": month, "return": round(float(value), 2)}
            for month, value in monthly_returns.items()
        ],
        "equity": [
            {"date": date, "value": round(float(value), 2)}
            for date, value in zip(df["date"], df["equity"])
        ],
        "drawdown": [
            {"date": date, "dd": round(float(value), 2)}
            for date, value in zip(df["date"], df["drawdown"])
        ],
    }
