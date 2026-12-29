import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { BarChart3, Brain, FlaskConical, Home, LineChart, Newspaper, Settings, Wallet } from 'lucide-react';
import Card from './components/Card';
import Topbar from './components/Topbar';
import LoadStatus from './components/LoadStatus';
import Dashboard from './pages/Dashboard';
import StrategyExplorer from './pages/StrategyExplorer';
import AlphaLab from './pages/AlphaLab';
import MarketView from './pages/MarketView';
import Backtests from './pages/Backtests';
import Portfolio from './pages/Portfolio';
import NewsSentiment from './pages/NewsSentiment';
import SettingsPage from './pages/SettingsPage';
import Profile from './pages/Profile';
import {
  getMarket,
  getMarketOverview,
  getOptimizedPortfolio,
  getStrategy,
  getQuantAnalytics,
  getPortfolioOptimizer,
} from './services/api';
import './styles.css';

const nav = [
  ['Dashboard', Home], ['Strategy Explorer', FlaskConical], ['Alpha Lab', Brain], ['Market View', BarChart3], ['Portfolio', Wallet], ['Backtests', LineChart], ['News & Sentiment', Newspaper], ['Settings', Settings]
];

function Sidebar({ page, setPage }) {
  return <aside className="sidebar">
    <div className="brand"><div className="logo">◇</div><strong>QuantLens</strong></div>
    <nav>{nav.map(([n, Icon]) => <button key={n} onClick={() => setPage(n)} className={page === n ? 'active' : ''}><Icon size={16}/>{n}</button>)}</nav>
  </aside>
}

function App(){
  const [page,setPage]=useState('Dashboard');
  const [ticker, setTicker] = useState("SPY");
  const [timeframe, setTimeframe] = useState('1Y');
  const [data,setData]=useState({equity:[],monthly:[],drawdown:[],strategies:[]});
  const [marketOverview, setMarketOverview] = useState({ heatmap: [], volume_spikes: [] });
  const [portfolioData, setPortfolioData] = useState(null);
  const [portfolioMethod, setPortfolioMethod] = useState('equal_weight');
  const [strategyParams, setStrategyParams] = useState({
    shortWindow: 20,
    longWindow: 50,
    transactionCost: 0.001,
  });

  const [optimizer, setOptimizer] = useState(undefined);
  const [loadStatus, setLoadStatus] = useState('loading');
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    // Ignore answers that arrive after the user picked another ticker or timeframe.
    let current = true;
    setLoadStatus('loading');

    Promise.all([
      getMarket(ticker, timeframe),
      getQuantAnalytics(ticker, timeframe),
      getStrategy(
        'ma-crossover',
        `${ticker}?short_window=${strategyParams.shortWindow}&long_window=${strategyParams.longWindow}&transaction_cost=${strategyParams.transactionCost}`,
        timeframe
      ),
      getStrategy('mean-reversion', ticker, timeframe),
      getStrategy('momentum', ticker, timeframe),
      getStrategy('volatility-breakout', ticker, timeframe),
    ])
      .then(([marketData, analyticsData, maStrategy, mrStrategy, momentumStrategy, volStrategy]) => {
        if (!current) return;
        setLoadStatus('ready');
        setData({
          equity: marketData.equity,
          drawdown: marketData.drawdown,
          monthly: marketData.monthly,
          market: marketData,
          analytics: analyticsData,
          liveStrategy: maStrategy,
          strategies: [
            {
              name: maStrategy.name,
              category: 'Trend Following',
              return: maStrategy.total_return,
              alpha: maStrategy.excess_return,
              jensensAlpha: maStrategy.jensens_alpha,
              sharpe: maStrategy.sharpe_ratio,
              sortino: maStrategy.sortino_ratio,
              calmar: maStrategy.calmar_ratio,
              infoRatio: maStrategy.information_ratio,
              trackingError: maStrategy.tracking_error,
              beta: maStrategy.beta,
              var95: maStrategy.var_95,
              cvar95: maStrategy.cvar_95,
              drawdown: maStrategy.max_drawdown,
              turnover: maStrategy.turnover,
              curve: maStrategy.equity,
              benchmark: maStrategy.benchmark,
            },
            {
              name: mrStrategy.name,
              category: 'Mean Reversion',
              return: mrStrategy.total_return,
              alpha: mrStrategy.excess_return,
              jensensAlpha: mrStrategy.jensens_alpha,
              sharpe: mrStrategy.sharpe_ratio,
              sortino: mrStrategy.sortino_ratio,
              calmar: mrStrategy.calmar_ratio,
              infoRatio: mrStrategy.information_ratio,
              trackingError: mrStrategy.tracking_error,
              beta: mrStrategy.beta,
              var95: mrStrategy.var_95,
              cvar95: mrStrategy.cvar_95,
              drawdown: mrStrategy.max_drawdown,
              turnover: mrStrategy.turnover,
              curve: mrStrategy.equity,
              benchmark: mrStrategy.benchmark,
            },
            {
              name: momentumStrategy.name,
              category: 'Momentum',
              return: momentumStrategy.total_return,
              alpha: momentumStrategy.excess_return,
              jensensAlpha: momentumStrategy.jensens_alpha,
              sharpe: momentumStrategy.sharpe_ratio,
              sortino: momentumStrategy.sortino_ratio,
              calmar: momentumStrategy.calmar_ratio,
              infoRatio: momentumStrategy.information_ratio,
              trackingError: momentumStrategy.tracking_error,
              beta: momentumStrategy.beta,
              var95: momentumStrategy.var_95,
              cvar95: momentumStrategy.cvar_95,
              drawdown: momentumStrategy.max_drawdown,
              turnover: momentumStrategy.turnover,
              curve: momentumStrategy.equity,
              benchmark: momentumStrategy.benchmark,
            },
            {
              name: volStrategy.name,
              category: 'Volatility',
              return: volStrategy.total_return,
              alpha: volStrategy.excess_return,
              jensensAlpha: volStrategy.jensens_alpha,
              sharpe: volStrategy.sharpe_ratio,
              sortino: volStrategy.sortino_ratio,
              calmar: volStrategy.calmar_ratio,
              infoRatio: volStrategy.information_ratio,
              trackingError: volStrategy.tracking_error,
              beta: volStrategy.beta,
              var95: volStrategy.var_95,
              cvar95: volStrategy.cvar_95,
              drawdown: volStrategy.max_drawdown,
              turnover: volStrategy.turnover,
              curve: volStrategy.equity,
              benchmark: volStrategy.benchmark,
            },
          ],
        });
      })
      .catch((error) => {
        console.error('Failed to fetch data:', error);
        if (current) setLoadStatus('failed');
      });

    getMarketOverview()
      .then((result) => current && setMarketOverview(result))
      .catch((error) => console.error('Failed to fetch market overview:', error));

    getOptimizedPortfolio(portfolioMethod)
      .then((result) => current && setPortfolioData(result))
      .catch((error) => console.error('Failed to fetch portfolio:', error));

    return () => { current = false; };
  }, [ticker, timeframe, portfolioMethod, strategyParams, reloadKey]);

  useEffect(() => {
    let current = true;
    setOptimizer(undefined);
    getPortfolioOptimizer()
      .then((result) => current && setOptimizer(result))
      .catch((error) => {
        console.error('Failed to fetch optimizer:', error);
        if (current) setOptimizer(null);
      });
    return () => { current = false; };
  }, [reloadKey]);

  const strategies=data.strategies||[];

  return (
    <div className="app">
      <Sidebar page={page} setPage={setPage}/>
      <div className="content">
        <Topbar ticker={ticker} setTicker={setTicker} timeframe={timeframe} setTimeframe={setTimeframe} page={page} setPage={setPage}/>
        <LoadStatus status={loadStatus} onRetry={() => setReloadKey((key) => key + 1)}/>
        {page==='Dashboard'&&<Dashboard data={data} timeframe={timeframe}/>} 
        {page==='Strategy Explorer'&&<StrategyExplorer strategies={strategies} strategyParams={strategyParams} setStrategyParams={setStrategyParams}/>} 
        {page==='Alpha Lab'&&<AlphaLab data={data}/>} 
        {page==='Market View'&&<MarketView data={marketOverview}/>} 
        {page==='Backtests'&&<Backtests strategies={strategies} timeframe={timeframe}/>}

          {page==='Portfolio'&&<Portfolio portfolio={portfolioData} method={portfolioMethod} setMethod={setPortfolioMethod} optimizer={optimizer} timeframe={timeframe}/>} 
        {page==='News & Sentiment'&&<NewsSentiment marketOverview={marketOverview}/>}
        {page==='Settings'&&<SettingsPage ticker={ticker}/>} 
        {page==='Profile'&&<Profile data={data} strategies={strategies}/>}
      </div>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App/>);
