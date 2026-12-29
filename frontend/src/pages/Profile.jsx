import React from 'react';
import Card from '../components/Card';
import { fmt } from '../utils/format';

const activities = [
  'Added CAPM factor model analytics',
  'Integrated historical VaR and CVaR',
  'Built optimizer API endpoint',
  'Implemented portfolio volatility engine',
  'Connected FastAPI analytics backend',
];

export default function Profile({ data, strategies }) {
  const { market, analytics } = data;
  const show = (source, format) => (source ? format(source) : 'Loading...');

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">QuantLens Research Profile</p>

          <h1>Quantitative Research Workspace</h1>

          <p className="muted">
            Quant-focused portfolio analytics and strategy research environment.
          </p>
        </div>

        <div className="profile-avatar-large">
          A
        </div>
      </div>

      <div className="grid two">
        <Card title="Research Identity">
          <div className="summary">
            <div>
              <span>Primary Focus</span>
              <b>Portfolio Optimization</b>
            </div>

            <div>
              <span>Asset Universe</span>
              <b>Equities / ETFs</b>
            </div>

            <div>
              <span>Preferred Benchmark</span>
              <b>SPY</b>
            </div>

            <div>
              <span>Factor Framework</span>
              <b>CAPM / Risk-Based</b>
            </div>

            <div>
              <span>Research Style</span>
              <b>Systematic Quantitative</b>
            </div>
          </div>
        </Card>

        <Card title="Quant Metrics Snapshot">
          <div className="summary">
            <div>
              <span>Ticker</span>
              <b>{show(market, (m) => m.ticker)}</b>
            </div>
            <div>
              <span>Sharpe Ratio</span>
              <b>{show(market, (m) => m.sharpe_ratio.toFixed(2))}</b>
            </div>
            <div>
              <span>Annual Volatility</span>
              <b>{show(market, (m) => `${m.volatility}%`)}</b>
            </div>
            <div>
              <span>Beta vs SPY</span>
              <b>{show(analytics, (a) => a.beta?.toFixed(2))}</b>
            </div>
            <div>
              <span>Maximum Drawdown</span>
              <b className="bad">{show(market, (m) => fmt(m.max_drawdown, '%'))}</b>
            </div>
            <div>
              <span>Historical VaR 95%</span>
              <b className="bad">{show(analytics, (a) => fmt(a.value_at_risk_95, '%'))}</b>
            </div>
          </div>
        </Card>
      </div>

      <div className="grid two">
        <Card title="Strategy Backtests, Past Year">
          <div className="strategy-table">
            <div className="strategy-header">
              <span>Strategy</span>
              <span>Return</span>
              <span>Sharpe</span>
              <span>Drawdown</span>
            </div>

            {strategies.map((strategy) => (
              <div
                key={strategy.name}
                className="strategy-row"
              >
                <span>{strategy.name}</span>
                <span className={strategy.return >= 0 ? 'good' : 'bad'}>
                  {fmt(strategy.return, '%')}
                </span>
                <span>{strategy.sharpe.toFixed(2)}</span>
                <span className="bad">{fmt(strategy.drawdown, '%')}</span>
              </div>
            ))}
          </div>
        </Card>

        <Card title="Research Domains">
          <div className="tag-cloud">
            <span>Portfolio Optimization</span>
            <span>Risk Modeling</span>
            <span>VaR / CVaR</span>
            <span>CAPM</span>
            <span>Backtesting</span>
            <span>Time Series</span>
            <span>Volatility Analysis</span>
            <span>Alpha Research</span>
            <span>Factor Investing</span>
            <span>Systematic Trading</span>
          </div>
        </Card>
      </div>

      <Card title="Research Activity Timeline">
        <div className="activity-list">
          {activities.map((activity) => (
            <div
              key={activity}
              className="activity-item"
            >
              <div className="activity-dot" />
              <span>{activity}</span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}