import numpy as np
import pandas as pd

from app.quant_engine.config import (
    BENCHMARK,
    MARKET_RETURN,
    RISK_FREE_RATE,
    periods_per_year,
)
from app.quant_engine.market_data import load_prices
from app.quant_engine.monte_carlo import build_monte_carlo_payload
from app.quant_engine.risk_models import (
    calculate_returns,
    calculate_log_returns,
    annualized_volatility,
    historical_var,
    historical_cvar,
    max_drawdown,
    beta,
)
from app.quant_engine.factor_models import capm_expected_return


def _beta_to_benchmark(asset: pd.DataFrame, benchmark: pd.DataFrame) -> float:
    # Keep only dates both assets traded on, then compute returns. This matters
    # for assets like BTC-USD that also trade on weekends.
    prices = asset.merge(benchmark, on="date", suffixes=("_asset", "_benchmark"))
    return beta(
        prices["close_asset"].pct_change(),
        prices["close_benchmark"].pct_change(),
    )


def estimate_beta(ticker: str, prices: pd.DataFrame, timeframe: str) -> float:
    if ticker == BENCHMARK:
        return 1.0
    return _beta_to_benchmark(prices, load_prices(BENCHMARK, timeframe))


def build_price_simulation(ticker: str, timeframe: str) -> dict:
    """
    Simulate one year ahead with geometric Brownian motion.

    Volatility comes from the timeframe. The drift is the CAPM expected return,
    because an average of past returns is too noisy to extrapolate.
    """
    df = load_prices(ticker, timeframe)
    volatility = annualized_volatility(
        calculate_returns(df["close"]), periods_per_year(ticker)
    )
    expected_return = capm_expected_return(
        RISK_FREE_RATE, estimate_beta(ticker, df, timeframe), MARKET_RETURN
    )
    result = build_monte_carlo_payload(
        last_price=float(df["close"].iloc[-1]),
        mean_return=float(np.log1p(expected_return)),
        volatility=volatility,
        simulations=5000,
    )
    return {"ticker": ticker, "last_price": round(float(df["close"].iloc[-1]), 2), **result}


def build_quant_analytics_payload(ticker: str = "SPY", timeframe: str = "1Y"):
    df = load_prices(ticker, timeframe)
    price_series = df["close"]

    returns = calculate_returns(price_series)
    log_returns = calculate_log_returns(price_series)

    total_return = (price_series.iloc[-1] / price_series.iloc[0] - 1) * 100
    ann_vol = annualized_volatility(returns, periods_per_year(ticker)) * 100
    var_95 = historical_var(returns, 0.95) * 100
    cvar_95 = historical_cvar(returns, 0.95) * 100
    mdd = max_drawdown(price_series) * 100

    beta_value = estimate_beta(ticker, df, timeframe)
    capm_return = capm_expected_return(
        risk_free_rate=RISK_FREE_RATE,
        beta_value=beta_value,
        market_return=MARKET_RETURN,
    ) * 100

    return {
        "ticker": ticker,
        "timeframe": timeframe.upper(),
        "total_return": round(float(total_return), 2),
        "annualized_volatility": round(float(ann_vol), 2),
        "value_at_risk_95": round(float(var_95), 2),
        "conditional_var_95": round(float(cvar_95), 2),
        "max_drawdown": round(float(mdd), 2),
        "capm_expected_return": round(float(capm_return), 2),
        "risk_free_rate": round(RISK_FREE_RATE * 100, 2),
        "beta": round(beta_value, 2),
        "assumed_market_return": round(MARKET_RETURN * 100, 2),
        "observations": len(returns),
        "latest_log_return": round(float(log_returns.iloc[-1] * 100), 2),
    }
