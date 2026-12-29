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
