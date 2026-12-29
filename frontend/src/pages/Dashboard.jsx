import React from 'react';
import Chart, { Bars, Drawdown } from '../components/Chart';
import Metric from '../components/Metric';
import Card from '../components/Card';
import { fmt } from '../utils/format';

function Summary({ data }) {
  const market = data.market;

  const rows = market
    ? [
        ['Ticker', market.ticker, ''],
        ['Last Price', `$${market.price}`, ''],
        ['Total Return', fmt(market.total_return, '%'), market.total_return >= 0 ? 'good' : 'bad'],
        ['Sharpe Ratio', market.sharpe_ratio.toFixed(2), ''],
        ['Max Drawdown', fmt(market.max_drawdown, '%'), 'bad'],
        ['Volatility', `${market.volatility}%`, ''],
      ]
    : [['Loading', 'Fetching market data...', '']];

  return (
    <div className="summary">
      {rows.map(([a, b, c]) => (
        <div key={a}>
          <span>{a}</span>
          <b className={c}>{b}</b>
        </div>
      ))}
    </div>
  );
}

function Simulation({ simulation }) {
  const price = (key) => {
    if (simulation === null) return 'Unavailable';
    return simulation ? `$${simulation.summary[key].toFixed(2)}` : 'Loading...';
  };

  return (
    <Card title="Monte Carlo: Price in One Year">
      <p className="muted">
        5,000 random paths using past volatility and the CAPM expected return. A range of outcomes, not a prediction.
      </p>
      <div className="metrics">
        <Metric label="5th Percentile" value={price('percentile_5')} />
        <Metric label="Median" value={price('median_final_price')} />
        <Metric label="Average" value={price('expected_final_price')} />
        <Metric label="95th Percentile" value={price('percentile_95')} />
      </div>
    </Card>
  );
}

export default function Dashboard({ data, timeframe, simulation }) {
  return (
    <main className="page">
      <h1>Dashboard</h1>
      <p>Your quantitative overview</p>
      <p className="muted">Current analysis window: {timeframe} historical data</p>
      <div className="metrics">
        <Metric
          label="Total Return"
          value={data.market ? fmt(data.market.total_return, '%') : 'Loading...'}
          tone={data.market?.total_return >= 0 ? 'good' : 'bad'}
        />
        <Metric
          label="Sharpe Ratio"
          value={data.market ? data.market.sharpe_ratio.toFixed(2) : 'Loading...'}
        />
        <Metric
          label="Max Drawdown"
          value={data.market ? fmt(data.market.max_drawdown, '%') : 'Loading...'}
          tone="bad"
        />
        <Metric
          label="Volatility"
          value={data.market ? `${data.market.volatility}%` : 'Loading...'}
        />
        <Metric
          label="Price"
          value={data.market ? `$${data.market.price}` : 'Loading...'}
        />
        <Metric
          label="VaR 95%"
          value={data.analytics ? `${data.analytics.value_at_risk_95}%` : 'Loading...'}
          tone="bad"
        />
        <Metric
          label="CVaR 95%"
          value={data.analytics ? `${data.analytics.conditional_var_95}%` : 'Loading...'}
          tone="bad"
        />
        <Metric
          label="CAPM Expected Return"
          value={data.analytics ? `${data.analytics.capm_expected_return}%` : 'Loading...'}
        />
        <Metric
          label="Latest Log Return"
          value={data.analytics ? `${data.analytics.latest_log_return}%` : 'Loading...'}
          tone={data.analytics?.latest_log_return >= 0 ? 'good' : 'bad'}
        />
      </div>
      <div className="grid two-one">
        <Card title="Equity Curve"><Chart data={data.equity} /></Card>
        <Card title="Performance Summary"><Summary data={data} /></Card>
      </div>
      <div className="grid two">
        <Card title="Quant Risk Model">
          <div className="summary">
            <div>
              <span>Historical VaR 95%</span>
              <b className="bad">{data.analytics ? `${data.analytics.value_at_risk_95}%` : 'Loading...'}</b>
            </div>
            <div>
              <span>Conditional VaR 95%</span>
              <b className="bad">{data.analytics ? `${data.analytics.conditional_var_95}%` : 'Loading...'}</b>
            </div>
            <div>
              <span>Annualized Volatility</span>
              <b>{data.analytics ? `${data.analytics.annualized_volatility}%` : 'Loading...'}</b>
            </div>
            <div>
              <span>Observations</span>
              <b>{data.analytics ? data.analytics.observations : 'Loading...'}</b>
            </div>
          </div>
        </Card>

        <Card title="Factor Model Assumptions">
          <div className="summary">
            <div>
              <span>Model</span>
              <b>CAPM</b>
            </div>
            <div>
              <span>Risk-Free Rate</span>
              <b>{data.analytics ? `${data.analytics.risk_free_rate}%` : 'Loading...'}</b>
            </div>
            <div>
              <span>Beta vs SPY</span>
              <b>{data.analytics ? data.analytics.beta : 'Loading...'}</b>
            </div>
            <div>
              <span>Market Return Assumption</span>
              <b>{data.analytics ? `${data.analytics.assumed_market_return}%` : 'Loading...'}</b>
            </div>
          </div>
        </Card>
      </div>
      <div className="grid two">
        <Card title="Monthly Returns"><Bars data={data.monthly} /></Card>
        <Card title="Drawdown"><Drawdown data={data.drawdown} /></Card>
      </div>
      <div className="grid">
        <Simulation simulation={simulation} />
      </div>
    </main>
  );
}
