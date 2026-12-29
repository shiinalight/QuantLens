import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.quant_engine.formula_parser import FormulaError, evaluate_formula

client = TestClient(app)


@pytest.fixture
def variables():
    close = pd.Series(np.linspace(100, 130, 80))
    return {"close": close, "returns": close.pct_change().fillna(0)}


@pytest.mark.parametrize(
    "formula",
    [
        "close > np.loadtxt('/etc/passwd')",
        "__import__('os').system('id')",
        "close.__class__",
        "[x for x in (1, 2)]",
        "9 ** 9 ** 9 > close",
        "pct_change(close, -5) > 0",
        "rolling_mean(close, 2.5) > 0",
        "rolling_mean(close, 1e999) > 0",
        "close",
        "1 > 0",
        "close >",
        "",
        "close > 1 & returns > 0",
        "close > " + "1 + " * 200 + "1",
    ],
)
def test_unsafe_or_invalid_formulas_are_rejected(formula, variables):
    with pytest.raises(FormulaError):
        evaluate_formula(formula, variables)


def test_valid_formulas_match_pandas(variables):
    close, returns = variables["close"], variables["returns"]
    expected = (close.rolling(5).mean() > close.rolling(20).mean()) & ~(returns < 0)
    for joiner, negate in (("&", "~"), ("and", "not ")):
        formula = (
            f"(rolling_mean(close, 5) > rolling_mean(close, 20)) {joiner} ({negate}(returns < 0))"
        )
        pd.testing.assert_series_equal(evaluate_formula(formula, variables), expected)


def test_alpha_endpoint(market):
    def run(formula):
        return client.post("/api/alpha/run", json={"ticker": "SPY", "formula": formula})

    assert run("rolling_mean(close, 20) > rolling_mean(close, 50)").status_code == 200
    assert run("close < 0").status_code == 200  # never invested, must not crash
    bad = run("open('x')")
    assert bad.status_code == 400
    assert "Unknown function" in bad.json()["detail"]
