import importlib.util
import pathlib

import numpy as np
import pandas as pd
import pytest

PATH = pathlib.Path(__file__).resolve().parents[1] / "research" / "momentum_study.py"
spec = importlib.util.spec_from_file_location("momentum_study", PATH)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


def make_closes(returns):
    days = pd.bdate_range("2005-01-03", periods=len(returns))
    return pd.DataFrame(100 * np.cumprod(1 + returns, axis=0), index=days, columns=study.ASSETS)


@pytest.fixture
def noise():
    """Random prices without any momentum."""
    closes = make_closes(np.random.default_rng(3).normal(0.0003, 0.01, (5400, 6)))
    return closes, pd.Series(0.0001, index=closes.index)


def test_no_future_prices_are_used(noise):
    closes, rate = noise
    changed = closes.copy()
    changed.iloc[3001:] *= 3
    before = study.momentum_excess(closes, rate, 20, 5)[:3001]
    after = study.momentum_excess(changed, rate, 20, 5)[:3001]
    pd.testing.assert_series_equal(before, after)


def test_costs_only_reduce_returns(noise):
    free, costly = (study.momentum_excess(*noise, 20, cost) for cost in (0, 10))
    assert (free >= costly - 1e-15).all() and free.sum() > costly.sum()


def test_noise_gives_no_evidence(noise):
    momentum, hold = study.momentum_excess(*noise, 20, 0), study.hold_excess(*noise)
    low, high = study.bootstrap(momentum, hold)["alpha"]
    assert low < 0 < high


def test_real_momentum_is_detected():
    # Returns that drift up for a while and then down for a while.
    trend = np.repeat(np.random.default_rng(4).choice([-0.002, 0.002], (54, 6)), 100, axis=0)
    closes = make_closes(trend + np.random.default_rng(5).normal(0, 0.008, (5400, 6)))
    rate = pd.Series(0.0, index=closes.index)
    momentum, hold = study.momentum_excess(closes, rate, 20, 5), study.hold_excess(closes, rate)
    assert study.bootstrap(momentum, hold)["alpha"][0] > 0


def test_report_is_complete(noise):
    report = study.build_report(*noise)
    assert "no reliable evidence" in report
    assert "nan%" not in report and " nan" not in report
