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
  getMonteCarlo,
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

// Short names used by the strategy tables and cards.
function toRow(result, category) {
  return {
    name: result.name,
    category,
    return: result.total_return,
    alpha: result.excess_return,
    jensensAlpha: result.jensens_alpha,
    sharpe: result.sharpe_ratio,
    sortino: result.sortino_ratio,
    infoRatio: result.information_ratio,
    beta: result.beta,
    var95: result.var_95,
    cvar95: result.cvar_95,
    drawdown: result.max_drawdown,
    turnover: result.turnover,
    curve: result.equity,
    benchmark: result.benchmark,
  };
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
  const [simulation, setSimulation] = useState(undefined);
  const [loadStatus, setLoadStatus] = useState('loading');
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    // Ignore answers that arrive after the user picked another ticker or timeframe.
    let current = true;
    setLoadStatus('loading');

    const options = { timeframe, transaction_cost: strategyParams.transactionCost };

    Promise.all([
      getMarket(ticker, timeframe),
      getQuantAnalytics(ticker, timeframe),
      getStrategy('ma-crossover', ticker, {
        ...options,
        short_window: Math.max(1, strategyParams.shortWindow),
        long_window: Math.max(1, strategyParams.longWindow),
      }),
      getStrategy('mean-reversion', ticker, options),
      getStrategy('momentum', ticker, options),
      getStrategy('rising-volatility', ticker, options),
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
            toRow(maStrategy, 'Trend Following'),
            toRow(mrStrategy, 'Mean Reversion'),
            toRow(momentumStrategy, 'Momentum'),
            toRow(volStrategy, 'Volatility'),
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

  useEffect(() => {
    let current = true;
    setSimulation(undefined);
    getMonteCarlo(ticker, timeframe)
      .then((result) => current && setSimulation(result))
      .catch((error) => {
        console.error('Failed to fetch simulation:', error);
        if (current) setSimulation(null);
      });
    return () => { current = false; };
  }, [ticker, timeframe, reloadKey]);

  const strategies=data.strategies||[];

  return (
    <div className="app">
      <Sidebar page={page} setPage={setPage}/>
      <div className="content">
        <Topbar ticker={ticker} setTicker={setTicker} timeframe={timeframe} setTimeframe={setTimeframe} page={page} setPage={setPage}/>
        <LoadStatus status={loadStatus} onRetry={() => setReloadKey((key) => key + 1)}/>
        {page==='Dashboard'&&<Dashboard data={data} timeframe={timeframe} simulation={simulation}/>} 
        {page==='Strategy Explorer'&&<StrategyExplorer strategies={strategies} strategyParams={strategyParams} setStrategyParams={setStrategyParams}/>} 
        {page==='Alpha Lab'&&<AlphaLab data={data}/>} 
        {page==='Market View'&&<MarketView data={marketOverview}/>} 
        {page==='Backtests'&&<Backtests strategies={strategies} timeframe={timeframe}/>}

          {page==='Portfolio'&&<Portfolio portfolio={portfolioData} method={portfolioMethod} setMethod={setPortfolioMethod} optimizer={optimizer} timeframe={timeframe}/>} 
        {page==='News & Sentiment'&&<NewsSentiment marketOverview={marketOverview}/>}
        {page==='Settings'&&<SettingsPage ticker={ticker} timeframe={timeframe} transactionCost={strategyParams.transactionCost}/>} 
        {page==='Profile'&&<Profile data={data} strategies={strategies}/>}
      </div>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App/>);
