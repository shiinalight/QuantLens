import yfinance as yf

from app.quant_engine.portfolio_optimization import TRADING_DAYS, optimize_max_sharpe

ASSETS = ["SPY", "QQQ", "IWM", "TLT"]
RISK_FREE_RATE = 0.04


def build_max_sharpe_portfolio(period: str = "1y") -> dict:
    """
    Maximum Sharpe weights from historical returns.

    In-sample: the weights are fitted to the same period they are measured on,
    so the Sharpe ratio describes the past and is not a forecast.
    """
    prices = yf.download(ASSETS, period=period, auto_adjust=True, progress=False)["Close"]
    returns = prices[ASSETS].pct_change(fill_method=None).dropna()

    if len(returns) < 2:
        raise ValueError("Not enough price data for the optimizer")

    result = optimize_max_sharpe(
        returns.mean() * TRADING_DAYS,
        returns.cov() * TRADING_DAYS,
        RISK_FREE_RATE,
    )
    return {**result, "risk_free_rate": RISK_FREE_RATE * 100, "period": period}
