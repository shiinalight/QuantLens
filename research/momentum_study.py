"""
Does 20-day momentum survive trading costs and out-of-sample testing?

Run from the repository root:  python research/momentum_study.py
Writes research/RESULTS.md and research/momentum.png.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# All choices are fixed here, before looking at any test result.
ASSETS = ["SPY", "QQQ", "IWM", "EFA", "TLT", "GLD"]
START, END = "2004-12-01", "2026-12-01"
TRAIN_END = "2015-12-31"
LOOKBACK = 20
OTHER_LOOKBACKS = [60, 120, 250]
COSTS_BPS = [0, 1, 5, 10]
MAIN_COST = 5
BLOCK_DAYS = 20
RESAMPLES = 2000
YEAR = 252

FOLDER = Path(__file__).resolve().parent


def load_data() -> tuple[pd.DataFrame, pd.Series]:
    """Closing prices and the daily return of 13-week US Treasury bills."""
    import yfinance as yf

    closes = yf.download(ASSETS, start=START, end=END, auto_adjust=True, progress=False)
    closes = closes["Close"][ASSETS].dropna()
    bills = yf.download("^IRX", start=START, end=END, auto_adjust=True, progress=False)
    rate = bills["Close"].squeeze().reindex(closes.index).ffill().bfill() / 100 / YEAR

    if len(closes) < 15 * YEAR or rate.isna().any():
        raise SystemExit("Yahoo returned incomplete data. Please try again later.")
    return closes, rate


def momentum_excess(closes, rate, lookback, cost_bps) -> pd.Series:
    """
    Daily return above cash of an equal-weight momentum portfolio.

    Each asset is held while it is above its price `lookback` days ago, and
    otherwise swapped for cash. The signal at one close earns the next day's return.
    """
    held = (closes.pct_change(lookback) > 0).astype(float).shift(1, fill_value=0.0)
    trades = held.diff().abs().fillna(0)
    excess = closes.pct_change().fillna(0).sub(rate, axis=0)
    return (held * excess - trades * cost_bps / 10_000).mean(axis=1)


def hold_excess(closes, rate) -> pd.Series:
    """Daily return above cash of holding all assets in equal weight."""
    return closes.pct_change().fillna(0).sub(rate, axis=0).mean(axis=1)


def sharpe(excess) -> float:
    return float(np.mean(excess) / np.std(excess, ddof=1) * np.sqrt(YEAR))


def alpha(strategy, benchmark) -> float:
    """Yearly return that market exposure (beta) does not explain."""
    beta = np.cov(strategy, benchmark)[0, 1] / np.var(benchmark, ddof=1)
    return float((np.mean(strategy) - beta * np.mean(benchmark)) * YEAR)


def bootstrap(strategy, benchmark, seed=0) -> dict:
    """
    95% confidence intervals from resampling blocks of days.

    Blocks keep short-term dependence between days, and both series use the same
    blocks so that they are always compared on the same days.
    """
    strategy, benchmark = np.asarray(strategy), np.asarray(benchmark)
    rng = np.random.default_rng(seed)
    count = len(strategy)
    blocks = int(np.ceil(count / BLOCK_DAYS))
    alphas, differences = [], []

    for _ in range(RESAMPLES):
        starts = rng.integers(0, count, blocks)
        days = ((starts[:, None] + np.arange(BLOCK_DAYS)) % count).ravel()[:count]
        alphas.append(alpha(strategy[days], benchmark[days]))
        differences.append(sharpe(strategy[days]) - sharpe(benchmark[days]))

    return {
        "alpha": np.percentile(alphas, [2.5, 97.5]),
        "sharpe_difference": np.percentile(differences, [2.5, 97.5]),
    }


def describe(excess, rate) -> str:
    """Table cells: yearly return, Sharpe ratio and maximum drawdown."""
    growth = (1 + excess + rate).cumprod()
    yearly = growth.iloc[-1] ** (YEAR / len(growth)) - 1
    path = np.concatenate([[1.0], growth.to_numpy()])
    drawdown = (path / np.maximum.accumulate(path) - 1).min()
    return f"{yearly:.1%} | {sharpe(excess):.2f} | {drawdown:.1%}"


def conclusion(alpha_interval, difference_interval) -> str:
    low, high = alpha_interval
    if low > 0:
        text = "After costs, momentum earned a positive alpha out of sample, and the interval excludes zero."
    elif high < 0:
        text = "After costs, momentum had a negative alpha out of sample, and the interval excludes zero."
    else:
        text = (
            "There is no reliable evidence that 20-day momentum adds value after costs. "
            "The confidence interval for alpha includes zero."
        )
    if difference_interval[0] > 0:
        return text + " Its Sharpe ratio was also reliably higher than buy and hold."
    if difference_interval[1] < 0:
        return text + " Its Sharpe ratio was reliably lower than buy and hold."
    return text + " Its Sharpe ratio was not reliably different from buy and hold."


def build_report(closes, rate) -> str:
    # Skip the first year, so that every lookback starts on the same day.
    warm = closes.index[max(OTHER_LOOKBACKS) + 1]
    periods = {"Train": slice(warm, TRAIN_END), "Test": slice(pd.Timestamp(TRAIN_END) + pd.Timedelta(days=1), None)}
    hold = hold_excess(closes, rate)
    test = periods["Test"]

    main = momentum_excess(closes, rate, LOOKBACK, MAIN_COST)
    intervals = bootstrap(main[test], hold[test])
    a, d = intervals["alpha"], intervals["sharpe_difference"]

    lines = [
        "# Does 20-day momentum survive costs and out-of-sample testing?",
        "",
        f"**{conclusion(a, d)}**",
        "",
        f"Test period, {MAIN_COST} basis points per trade:",
        "",
        f"- Alpha: {alpha(main[test], hold[test]):.1%} per year (95% interval {a[0]:.1%} to {a[1]:.1%})",
        f"- Sharpe ratio minus buy and hold: {sharpe(main[test]) - sharpe(hold[test]):.2f}"
        f" (95% interval {d[0]:.2f} to {d[1]:.2f})",
        "",
        "![Growth of 1 dollar](./momentum.png)",
        "",
        "## Results by trading cost",
        "",
        "| Period | Portfolio | Return per year | Sharpe | Max drawdown |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, days in periods.items():
        lines.append(f"| {name} | Buy and hold | {describe(hold[days], rate[days])} |")
        for cost in COSTS_BPS:
            series = momentum_excess(closes, rate, LOOKBACK, cost)[days]
            lines.append(f"| {name} | Momentum, {cost} bps | {describe(series, rate[days])} |")

    lookbacks = [LOOKBACK, *OTHER_LOOKBACKS]
    scores = {
        n: [sharpe(momentum_excess(closes, rate, n, MAIN_COST)[days]) for days in periods.values()]
        for n in lookbacks
    }
    best = max(lookbacks, key=lambda n: scores[n][0])
    lines += [
        "",
        "## Is 20 days special?",
        "",
        f"Sharpe ratios at {MAIN_COST} basis points. Picking the best lookback in the train period"
        f" gives {best} days.",
        "",
        "| Lookback | Train | Test |",
        "| --- | --- | --- |",
        *[f"| {n} days | {scores[n][0]:.2f} | {scores[n][1]:.2f} |" for n in lookbacks],
        f"| Buy and hold | {sharpe(hold[periods['Train']]):.2f} | {sharpe(hold[test]):.2f} |",
        "",
        "## Method",
        "",
        f"- Assets: {', '.join(ASSETS)}, equal weight, daily closes from Yahoo Finance.",
        f"- Train: {warm:%Y-%m-%d} to {TRAIN_END}. Test: 2016-01-01 to {closes.index[-1]:%Y-%m-%d}.",
        f"- Rule: hold an asset while it is above its price {LOOKBACK} days ago, otherwise hold cash.",
        "- The signal at one close earns the next day's return, so no future price is used.",
        "- Cash earns the 13-week US Treasury bill rate. Costs are charged on every switch.",
        f"- Intervals: {RESAMPLES:,} bootstrap resamples of {BLOCK_DAYS}-day blocks.",
        "",
        "## Limits",
        "",
        "- These ETFs were chosen today because they are large and still exist, which favours survivors.",
        "- Daily rebalancing to equal weight is assumed to be free for both portfolios.",
        "- Trading exactly at the closing price is optimistic.",
        "- One test period is one sample. The result may not hold for other markets or years.",
        "",
    ]
    return "\n".join(lines)


def draw_chart(closes, rate, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    start = closes.index[max(OTHER_LOOKBACKS) + 1]
    lines = {
        "Buy and hold": (hold_excess(closes, rate), "#64748b"),
        f"Momentum, {MAIN_COST} bps": (momentum_excess(closes, rate, LOOKBACK, MAIN_COST), "#7c3aed"),
    }
    figure, axis = plt.subplots(figsize=(10, 5))
    for label, (excess, color) in lines.items():
        growth = (1 + (excess + rate)[start:]).cumprod()
        axis.plot(growth.index, growth, label=label, color=color)
    axis.axvline(pd.Timestamp(TRAIN_END), color="black", linestyle="--", linewidth=1)
    axis.annotate(" Test period", (pd.Timestamp(TRAIN_END), 0.95), xycoords=("data", "axes fraction"))
    axis.set_yscale("log")
    axis.yaxis.set_major_formatter(lambda value, _: f"${value:g}")
    axis.yaxis.set_minor_formatter(lambda value, _: f"${value:g}" if value in (2, 3, 5) else "")
    axis.set_title("Growth of $1, six ETFs in equal weight (log scale)")
    axis.legend(loc="lower right", frameon=False)
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()
    figure.savefig(path, dpi=150)


def main() -> None:
    closes, rate = load_data()
    report = build_report(closes, rate)
    draw_chart(closes, rate, FOLDER / "momentum.png")
    (FOLDER / "RESULTS.md").write_text(report, encoding="utf-8")
    print("\n".join(report.split("\n")[:8]))
    print("Saved research/RESULTS.md and research/momentum.png")


if __name__ == "__main__":
    main()
