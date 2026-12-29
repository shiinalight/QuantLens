import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.mark.parametrize("ticker", ["SPY", "BTC-USD"])
@pytest.mark.parametrize("timeframe", ["1M", "3M", "1Y"])
def test_pages_agree_on_the_same_window(market, ticker, timeframe):
    prices = client.get(f"/api/market/{ticker}?timeframe={timeframe}").json()
    analytics = client.get(f"/api/analytics/{ticker}?timeframe={timeframe}").json()
    assert prices["total_return"] == analytics["total_return"]
    assert prices["volatility"] == analytics["annualized_volatility"]
    assert len(prices["equity"]) == analytics["observations"] + 1


def test_window_uses_calendar_months(market):
    equity = client.get("/api/market/BTC-USD?timeframe=1Y").json()["equity"]
    assert equity[0]["date"] == "2025-06-30"
    assert equity[-1]["date"] == "2026-06-30"


def test_repeated_requests_use_the_cache(market):
    for _ in range(3):
        client.get("/api/market/SPY")
        client.get("/api/analytics/SPY")
    assert market == ["SPY"]


def test_unknown_ticker_gives_a_clear_error(market):
    response = client.get("/api/market/NOPE")
    assert response.status_code == 502
    assert "NOPE" in response.json()["detail"]


def test_monthly_returns_compound_to_the_total_return(market):
    body = client.get("/api/market/SPY?timeframe=1Y").json()
    total = 1
    for month in body["monthly"]:
        total *= 1 + month["return"] / 100
    assert (total - 1) * 100 == pytest.approx(body["total_return"], abs=0.2)
