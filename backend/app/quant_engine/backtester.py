import pandas as pd

from app.quant_engine.config import RISK_FREE_RATE, periods_per_year
from app.quant_engine.market_data import in_timeframe
from app.quant_engine.metrics import calculate_metrics


def run_backtest(
    history: pd.DataFrame,
    signal: pd.Series,
    ticker: str,
    timeframe: str,
    transaction_cost: float,
) -> dict:
    """
    Long/cash backtest of one asset.

    A signal at today's close is traded at that close and earns tomorrow's
    return, so no future price is used. Cash earns the risk-free rate. The first
    day of the timeframe is the starting point: nothing is held before it.
    """
    periods = periods_per_year(ticker)
    window = in_timeframe(history["date"], timeframe)

    position = signal.astype(float).shift(1, fill_value=0.0)[window].reset_index(drop=True)
    asset = history["close"].pct_change()[window].reset_index(drop=True)
    position.iloc[0] = 0.0
    asset.iloc[0] = 0.0

    trades = position.diff().abs().fillna(0)
    cash = (1 - position) * RISK_FREE_RATE / periods
    cash.iloc[0] = 0.0
    returns = position * asset + cash - trades * transaction_cost

    dates = history["date"][window].tolist()
    closes = history["close"][window].tolist()
    equity = (1 + returns).cumprod() * 100
    benchmark = (1 + asset).cumprod() * 100

    def curve(values):
        return [{"date": day, "value": round(float(v), 2)} for day, v in zip(dates, values)]

    return {
        "ticker": ticker,
        "timeframe": timeframe.upper(),
        **calculate_metrics(returns.iloc[1:], asset.iloc[1:], periods),
        "benchmark_return": round(float(benchmark.iloc[-1] - 100), 2),
        "excess_return": round(float(equity.iloc[-1] - benchmark.iloc[-1]), 2),
        "turnover": round(float(trades.iloc[1:].mean() * periods * 100), 2),
        "transaction_cost": transaction_cost,
        "equity": curve(equity),
        "benchmark": curve(benchmark),
        "signal": [
            {"date": day, "close": round(close, 2), "position": int(held)}
            for day, close, held in zip(dates, closes, position)
        ],
    }
