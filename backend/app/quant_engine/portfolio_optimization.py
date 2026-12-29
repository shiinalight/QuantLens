"""Long-only portfolio weights. Returns and covariances must be annualized."""

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from app.quant_engine.config import RISK_FREE_RATE


def portfolio_return(weights: np.ndarray, expected_returns: pd.Series) -> float:
    return float(weights @ expected_returns.to_numpy())


def portfolio_volatility(weights: np.ndarray, covariance_matrix: pd.DataFrame) -> float:
    """sigma_p = sqrt(w^T * Cov * w)"""
    return float(np.sqrt(weights @ covariance_matrix.to_numpy() @ weights))


def portfolio_sharpe(weights, expected_returns, covariance_matrix) -> float:
    excess = portfolio_return(weights, expected_returns) - RISK_FREE_RATE
    return excess / portfolio_volatility(weights, covariance_matrix)


def _minimize(objective, count: int) -> np.ndarray:
    solution = minimize(
        objective,
        np.full(count, 1 / count),
        method="SLSQP",
        bounds=[(0, 1)] * count,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
    )
    if not solution.success:
        raise ValueError(f"Optimizer did not converge: {solution.message}")
    return solution.x


def equal_weights(expected_returns, covariance_matrix) -> np.ndarray:
    return np.full(len(expected_returns), 1 / len(expected_returns))


def inverse_volatility_weights(expected_returns, covariance_matrix) -> np.ndarray:
    """Less weight for volatile assets. Ignores correlations, unlike risk parity."""
    inverse = 1 / np.sqrt(np.diag(covariance_matrix))
    return inverse / inverse.sum()


def min_volatility_weights(expected_returns, covariance_matrix) -> np.ndarray:
    return _minimize(
        lambda w: portfolio_volatility(w, covariance_matrix), len(expected_returns)
    )


def max_sharpe_weights(expected_returns, covariance_matrix) -> np.ndarray:
    return _minimize(
        lambda w: -portfolio_sharpe(w, expected_returns, covariance_matrix),
        len(expected_returns),
    )
