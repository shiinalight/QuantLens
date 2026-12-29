from app.quant_engine.config import RISK_FREE_RATE, TRADING_DAYS
from app.quant_engine.market_data import load_closes
from app.quant_engine.portfolio_optimization import (
    max_sharpe_weights,
    portfolio_return,
    portfolio_sharpe,
    portfolio_volatility,
)

ASSETS = ["SPY", "QQQ", "IWM", "TLT"]


def build_max_sharpe_portfolio() -> dict:
    """
    Maximum Sharpe weights from the past year of returns.

    In-sample: the weights are fitted to the same period they are measured on,
    so the Sharpe ratio describes the past and is not a forecast.
    """
    returns = load_closes(ASSETS).pct_change().dropna()
    expected = returns.mean() * TRADING_DAYS
    covariance = returns.cov() * TRADING_DAYS
    weights = max_sharpe_weights(expected, covariance)

    return {
        "weights": {asset: round(float(w), 4) for asset, w in zip(ASSETS, weights)},
        "expected_return": round(portfolio_return(weights, expected) * 100, 2),
        "volatility": round(portfolio_volatility(weights, covariance) * 100, 2),
        "sharpe_ratio": round(portfolio_sharpe(weights, expected, covariance), 2),
        "risk_free_rate": RISK_FREE_RATE * 100,
    }
