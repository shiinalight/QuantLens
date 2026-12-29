import pandas as pd

from app.quant_engine.backtester import run_backtest
from app.quant_engine.market_data import in_timeframe, load_history

# Every rule returns True on days when the strategy wants to hold the asset.


def moving_average_crossover(close: pd.Series, short: int = 20, long: int = 50) -> pd.Series:
    """Hold while the short moving average is above the long one."""
    return close.rolling(short).mean() > close.rolling(long).mean()


def mean_reversion(close: pd.Series, lookback: int = 5) -> pd.Series:
    """Hold after a falling week, betting on a rebound."""
    return close.pct_change(lookback) < 0


def momentum(close: pd.Series, lookback: int = 20) -> pd.Series:
    """Hold while the price is above its level of one month ago."""
    return close.pct_change(lookback) > 0


def rising_volatility(close: pd.Series, lookback: int = 20) -> pd.Series:
    """Hold while volatility is above its own recent average."""
    volatility = close.pct_change().rolling(lookback).std()
    return volatility > volatility.rolling(lookback).mean()


RULES = {
    "mean-reversion": ("Mean Reversion 5D", mean_reversion),
    "momentum": ("Momentum 20D", momentum),
    "rising-volatility": ("Rising Volatility 20D", rising_volatility),
}


def run_strategy(name: str, ticker: str, timeframe: str, transaction_cost: float) -> dict:
    label, rule = RULES[name]
    history = load_history(ticker, timeframe)
    result = run_backtest(history, rule(history["close"]), ticker, timeframe, transaction_cost)
    return {"name": label, **result}


def run_moving_average(
    ticker: str, timeframe: str, transaction_cost: float, short: int, long: int
) -> dict:
    history = load_history(ticker, timeframe)
    close = history["close"]
    signal = moving_average_crossover(close, short, long)
    result = run_backtest(history, signal, ticker, timeframe, transaction_cost)

    # The signal chart also draws both averages.
    window = in_timeframe(history["date"], timeframe)
    averages = {"ma_short": close.rolling(short).mean(), "ma_long": close.rolling(long).mean()}
    for key, values in averages.items():
        for point, value in zip(result["signal"], values[window]):
            point[key] = None if pd.isna(value) else round(float(value), 2)

    return {"name": f"MA {short}/{long} Crossover", **result}
