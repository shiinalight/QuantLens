import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_beta_and_capm_use_the_ticker(market):
    spy = client.get("/api/analytics/SPY").json()
    double = client.get("/api/analytics/DOUBLE").json()
    assert spy["beta"] == 1 and spy["capm_expected_return"] == 10
    assert double["beta"] == pytest.approx(2, abs=0.02)
    assert double["capm_expected_return"] == pytest.approx(16, abs=0.1)
    assert client.get("/api/analytics/BTC-USD").status_code == 200


def test_simulation_matches_the_capm_drift(market):
    body = client.get("/api/monte-carlo/DOUBLE").json()
    summary = body["summary"]
    assert summary["percentile_5"] < summary["median_final_price"] < summary["percentile_95"]
    # CAPM expects 16% for beta 2, so the average path should gain about that much.
    growth = summary["expected_final_price"] / body["last_price"]
    assert growth == pytest.approx(1.16, abs=0.02)
