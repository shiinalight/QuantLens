"""Assumptions shared by every calculation."""

RISK_FREE_RATE = 0.04
MARKET_RETURN = 0.10
BENCHMARK = "SPY"
TRADING_DAYS = 252
CRYPTO_DAYS = 365


def periods_per_year(ticker: str) -> int:
    """Crypto trades every day of the year, stocks about 252 days."""
    return CRYPTO_DAYS if ticker.endswith("-USD") else TRADING_DAYS
