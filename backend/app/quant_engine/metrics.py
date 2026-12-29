import numpy as np
import pandas as pd

from app.quant_engine.config import RISK_FREE_RATE, TRADING_DAYS
from app.quant_engine.factor_models import calculate_alpha, capm_expected_return

# Standard deviations below this are rounding noise from constant returns.
TINY = 1e-12


def sharpe_ratio(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    """Annualized return above the risk-free rate per unit of volatility."""
    excess = returns - RISK_FREE_RATE / periods
    deviation = excess.std()
    return float(excess.mean() / deviation * np.sqrt(periods)) if deviation > TINY else 0.0


def sortino_ratio(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    """Like Sharpe, but only returns below the risk-free rate count as risk."""
    excess = returns - RISK_FREE_RATE / periods
    if excess.std() <= TINY:
        return 0.0
    downside = np.sqrt((excess.clip(upper=0) ** 2).mean())
    return float(excess.mean() / downside * np.sqrt(periods)) if downside > TINY else 0.0


def calculate_metrics(
    strategy_returns, benchmark_returns=None, periods: int = TRADING_DAYS
) -> dict:
    """Performance and risk figures from daily returns. Percentages are in %."""
    returns = pd.Series(strategy_returns, dtype=float).reset_index(drop=True)
    if benchmark_returns is None:
        benchmark = pd.Series(0.0, index=returns.index)
    else:
        benchmark = pd.Series(benchmark_returns, dtype=float).reset_index(drop=True)

    # Start at 1 so that a loss on the first day counts as a drawdown.
    equity = pd.concat([pd.Series([1.0]), (1 + returns).cumprod()])
    max_drawdown = (equity / equity.cummax() - 1).min()
    total_return = equity.iloc[-1] - 1
    cagr = equity.iloc[-1] ** (periods / len(returns)) - 1

    active = returns - benchmark
    tracking_error = active.std()

    variance = benchmark.var()
    beta = returns.cov(benchmark) / variance if variance > TINY else 0.0
    jensens_alpha = calculate_alpha(
        returns.mean() * periods,
        capm_expected_return(RISK_FREE_RATE, beta, benchmark.mean() * periods),
    )

    var_95 = np.percentile(returns, 5)
    cvar_95 = returns[returns <= var_95].mean()

    figures = {
        "total_return": total_return * 100,
        "volatility": returns.std() * np.sqrt(periods) * 100,
        "sharpe_ratio": sharpe_ratio(returns, periods),
        "sortino_ratio": sortino_ratio(returns, periods),
        "max_drawdown": max_drawdown * 100,
        "cagr": cagr * 100,
        "calmar_ratio": cagr / abs(max_drawdown) if max_drawdown < 0 else 0,
        "tracking_error": tracking_error * np.sqrt(periods) * 100,
        "information_ratio": (
            active.mean() / tracking_error * np.sqrt(periods) if tracking_error > TINY else 0
        ),
        "beta": beta,
        "jensens_alpha": jensens_alpha * 100,
        "var_95": var_95 * 100,
        "cvar_95": cvar_95 * 100,
    }
    return {name: round(float(value), 2) for name, value in figures.items()}
