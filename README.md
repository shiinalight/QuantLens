# QuantLens

QuantLens is a quantitative finance dashboard I built to learn backtesting and risk. It uses Python, FastAPI, React, and Vite to explore market data, measure portfolio risk, and test simple trading strategies.

**Live app:** [quant-lens-five.vercel.app](https://quant-lens-five.vercel.app) (the free server sleeps when idle, so the first load can take a minute or two)

**Study:** [Does 20-day momentum survive costs and out-of-sample testing?](./research/RESULTS.md) On six ETFs from 2016 to 2026, I found no reliable evidence that it does.

## Dashboard Overview

![Dashboard](./assets/Dashboard.png)

## Product Gallery

| Strategy Explorer                                      |
| ------------------------------------------------------ |
| ![Strategy Explorer](./assets/Strategy%20Explorer.png) |

| Market View                              | Portfolio                            |
| ---------------------------------------- | ------------------------------------ |
| ![Market View](./assets/Market_View.png) | ![Portfolio](./assets/Portfolio.png) |

| Alpha Lab                           |
| ----------------------------------- |
| ![Alpha Lab](./assets/AlphaLab.png) |

## What It Does

- **Dashboard:** return, volatility, Sharpe, drawdown, historical VaR and CVaR, CAPM expected return, and a Monte Carlo price simulation
- **Strategy Explorer and Backtests:** four rule-based strategies compared with buy and hold
- **Alpha Lab:** test your own formula, such as `close > rolling_mean(close, 20)`
- **Portfolio:** equal weight, inverse volatility, minimum volatility, and maximum Sharpe
- **Market View and Daily Movers:** a watchlist of 12 US stocks

## Strategies

| Strategy | Holds the asset while |
| --- | --- |
| MA Crossover | the 20-day average is above the 50-day average |
| Mean Reversion 5D | the 5-day return is negative |
| Momentum 20D | the 20-day return is positive |
| Rising Volatility 20D | 20-day volatility is above its own 20-day average |

## Backtest Assumptions

- A signal at one close earns the next day's return, so no future price is used.
- Strategies are either fully invested or in cash. There is no shorting or leverage.
- Every trade costs 0.10% by default.
- Cash earns 4% per year, the same risk-free rate that all Sharpe ratios use.
- Stocks use 252 trading days per year, crypto uses 365.
- CAPM assumes a 10% market return. Beta is measured against SPY.

## Limits

- One to five years of data is too short to prove that a strategy works. The dashboard is for exploring, and the study tests one idea more carefully.
- Optimized portfolios are fitted to the same year they are measured on, so they look better than real trading would.
- Prices come from Yahoo Finance through `yfinance` and can contain errors.
- This is not investment advice.

## Formulas

### Returns

Simple return:

```math
R_t = \frac{P_t}{P_{t-1}} - 1
```

Logarithmic return:

```math
r_t = \ln\left(\frac{P_t}{P_{t-1}}\right)
```

### Volatility

Annualized volatility:

```math
\sigma_{annual} = \sigma_{daily}\sqrt{252}
```

### Maximum Drawdown

Measures the largest peak-to-trough portfolio decline:

```math
MDD = \min\left(\frac{P_t}{\max(P_0,\dots,P_t)} - 1\right)
```

### Value at Risk (VaR)

Historical Value at Risk estimates the loss threshold at a selected confidence interval.

```math
VaR_\alpha = Quantile_\alpha(R)
```

Example:

- 95% VaR = -2.5%
- Only 5% of trading days are expected to lose more than 2.5%

### Conditional Value at Risk (CVaR)

Expected loss beyond the VaR threshold:

```math
CVaR_\alpha = E[R \mid R \le VaR_\alpha]
```

### Capital Asset Pricing Model (CAPM)

Expected return according to systematic market risk:

```math
E(R_i) = R_f + \beta_i(E(R_m)-R_f)
```

Where:

- $R_f$ = risk-free rate
- $\beta_i$ = asset beta
- $E(R_m)$ = expected market return

## Project Structure

```text
QuantLens
├── backend/app
│   ├── main.py
│   ├── api/routes.py
│   └── quant_engine
│       ├── config.py                  shared assumptions
│       ├── market_data.py             downloads, cache, timeframes
│       ├── strategies.py              trading rules
│       ├── backtester.py              one engine for every strategy
│       ├── metrics.py                 performance and risk figures
│       ├── formula_parser.py          safe parser for Alpha Lab
│       ├── alpha_executor.py          runs Alpha Lab formulas
│       ├── analytics.py               dashboard figures and simulation
│       ├── risk_models.py             VaR, CVaR, beta, volatility
│       ├── factor_models.py           CAPM and Jensen's alpha
│       ├── monte_carlo.py             price simulation
│       ├── portfolio_optimization.py  portfolio weights
│       ├── portfolio.py               portfolio page
│       ├── optimizer_service.py       maximum Sharpe card
│       └── market_overview.py         watchlist
├── frontend/src
│   ├── components
│   ├── pages
│   └── services/api.js
├── research                           momentum study
└── tests
```

## API

| Endpoint | Returns |
| --- | --- |
| `GET /api/market/{ticker}` | prices, equity curve, drawdown, monthly returns |
| `GET /api/analytics/{ticker}` | risk figures, beta, CAPM |
| `GET /api/monte-carlo/{ticker}` | simulated prices in one year |
| `GET /api/strategy/{name}/{ticker}` | backtest of `ma-crossover`, `mean-reversion`, `momentum` or `rising-volatility` |
| `POST /api/alpha/run` | backtest of a formula |
| `GET /api/portfolio/{method}` | `equal_weight`, `inverse_volatility`, `min_volatility` or `max_sharpe` |
| `GET /api/portfolio/optimizer` | maximum Sharpe weights for SPY, QQQ, IWM and TLT |
| `GET /api/market-overview` | watchlist movers |

Ticker endpoints accept `?timeframe=` with `1M`, `3M`, `6M`, `1Y`, `3Y` or `5Y`. With the backend running, interactive docs are at `http://127.0.0.1:8000/docs`.

## Run It Locally

Backend, with Python 3.11:

```bash
git clone https://github.com/shiinalight/QuantLens.git
cd QuantLens/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend, in a second terminal:

```bash
cd QuantLens/frontend
npm install
npm run dev
```

Then open `http://localhost:5173`. The frontend reads the backend address from `frontend/.env.local`.

Tests and study, from the `QuantLens` folder with the backend environment active:

```bash
python -m pytest tests
pip install -r research/requirements.txt
python research/momentum_study.py
```

## Next Steps

- Walk-forward testing in the dashboard
- Fama-French factor regression
- Black-Scholes option pricing

## License

[MIT](./LICENSE)

## Author

Built by Nooshin Pourkamali.
