# Does 20-day momentum survive costs and out-of-sample testing?

**There is no reliable evidence that 20-day momentum adds value after costs. The confidence interval for alpha includes zero. Its Sharpe ratio was not reliably different from buy and hold.**

Test period, 5 basis points per trade:

- Alpha: 0.9% per year (95% interval -2.6% to 4.3%)
- Sharpe ratio minus buy and hold: -0.13 (95% interval -0.60 to 0.34)

![Growth of 1 dollar](./momentum.png)

## Results by trading cost

| Period | Portfolio | Return per year | Sharpe | Max drawdown |
| --- | --- | --- | --- | --- |
| Train | Buy and hold | 8.4% | 0.55 | -36.4% |
| Train | Momentum, 0 bps | 6.3% | 0.64 | -9.8% |
| Train | Momentum, 1 bps | 6.0% | 0.61 | -9.8% |
| Train | Momentum, 5 bps | 4.9% | 0.49 | -10.0% |
| Train | Momentum, 10 bps | 3.6% | 0.34 | -10.4% |
| Test | Buy and hold | 11.1% | 0.69 | -26.0% |
| Test | Momentum, 0 bps | 7.7% | 0.71 | -15.5% |
| Test | Momentum, 1 bps | 7.5% | 0.68 | -15.7% |
| Test | Momentum, 5 bps | 6.5% | 0.56 | -16.5% |
| Test | Momentum, 10 bps | 5.3% | 0.41 | -17.6% |

## Is 20 days special?

Sharpe ratios at 5 basis points. Picking the best lookback in the train period gives 120 days.

| Lookback | Train | Test |
| --- | --- | --- |
| 20 days | 0.49 | 0.56 |
| 60 days | 0.46 | 0.69 |
| 120 days | 0.71 | 0.64 |
| 250 days | 0.57 | 0.52 |
| Buy and hold | 0.55 | 0.69 |

## Method

- Assets: SPY, QQQ, IWM, EFA, TLT, GLD, equal weight, daily closes from Yahoo Finance.
- Train: 2005-11-29 to 2015-12-31. Test: 2016-01-01 to 2026-11-30.
- Rule: hold an asset while it is above its price 20 days ago, otherwise hold cash.
- The signal at one close earns the next day's return, so no future price is used.
- Cash earns the 13-week US Treasury bill rate. Costs are charged on every switch.
- Intervals: 2,000 bootstrap resamples of 20-day blocks.

## Limits

- These ETFs were chosen today because they are large and still exist, which favours survivors.
- Daily rebalancing to equal weight is assumed to be free for both portfolios.
- Trading exactly at the closing price is optimistic.
- One test period is one sample. The result may not hold for other markets or years.
