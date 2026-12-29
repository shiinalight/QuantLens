from app.quant_engine.config import BENCHMARK, TRADING_DAYS
from app.quant_engine.market_data import load_closes
from app.quant_engine.metrics import calculate_metrics
from app.quant_engine.portfolio_optimization import (
    equal_weights,
    inverse_volatility_weights,
    max_sharpe_weights,
    min_volatility_weights,
)

TICKERS = ["SPY", "AAPL", "MSFT", "NVDA", "TSLA"]

METHODS = {
    "equal_weight": ("Equal Weight", equal_weights),
    "inverse_volatility": ("Inverse Volatility", inverse_volatility_weights),
    "min_volatility": ("Minimum Volatility", min_volatility_weights),
    "max_sharpe": ("Maximum Sharpe", max_sharpe_weights),
}


def build_optimized_portfolio(method: str) -> dict:
    """
    Past year of a portfolio that is rebalanced to fixed weights every day.

    Except for equal weight, the weights are fitted to the same year they are
    measured on, so the results are in-sample and look better than live trading.
    """
    name, find_weights = METHODS[method]
    returns = load_closes(TICKERS).pct_change().dropna()
    weights = find_weights(returns.mean() * TRADING_DAYS, returns.cov() * TRADING_DAYS)

    portfolio_returns = returns @ weights
    equity = (1 + portfolio_returns).cumprod() * 100

    return {
        "method": method,
        "method_name": name,
        "in_sample": method != "equal_weight",
        "tickers": TICKERS,
        "weights": [
            {"ticker": ticker, "weight": round(float(weight * 100), 2)}
            for ticker, weight in zip(TICKERS, weights)
        ],
        **calculate_metrics(portfolio_returns, returns[BENCHMARK]),
        "equity": [
            {"date": day.strftime("%Y-%m-%d"), "value": round(float(value), 2)}
            for day, value in equity.items()
        ],
    }
