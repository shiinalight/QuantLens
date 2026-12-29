from app.quant_engine.config import RISK_FREE_RATE, TRADING_DAYS
from app.quant_engine.market_data import load_closes
from app.quant_engine.portfolio_optimization import optimize_max_sharpe

ASSETS = ["SPY", "QQQ", "IWM", "TLT"]


def build_max_sharpe_portfolio() -> dict:
    """
    Maximum Sharpe weights from historical returns.

    In-sample: the weights are fitted to the same period they are measured on,
    so the Sharpe ratio describes the past and is not a forecast.
    """
    returns = load_closes(ASSETS).pct_change().dropna()

    result = optimize_max_sharpe(
        returns.mean() * TRADING_DAYS,
        returns.cov() * TRADING_DAYS,
        RISK_FREE_RATE,
    )
    return {**result, "risk_free_rate": RISK_FREE_RATE * 100}
