const RAW_API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').trim();
const API_BASE_URL =
  RAW_API_BASE_URL === '/api'
    ? ''
    : RAW_API_BASE_URL.replace(/\/$/, '');

// The free backend host sleeps when idle and needs time to wake up, so failed
// GET requests are retried with growing pauses. 4xx errors are not retried.
const RETRY_DELAYS_MS = [2000, 5000, 10000, 15000, 20000];
const REQUEST_TIMEOUT_MS = 60000;

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function fetchJson(path) {
  for (let attempt = 0; ; attempt += 1) {
    let error;
    try {
      const response = await fetch(`${API_BASE_URL}${path}`, {
        signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
      });
      if (response.ok) return await response.json();
      error = new Error(`API request failed: ${response.status}`);
      error.permanent = response.status >= 400 && response.status < 500;
    } catch (networkError) {
      error = networkError;
    }

    if (error.permanent || attempt >= RETRY_DELAYS_MS.length) throw error;
    await wait(RETRY_DELAYS_MS[attempt]);
  }
}

export function getDemo() {
  return fetchJson('/api/demo');
}

export function getMarket(ticker, timeframe = '1Y') {
  return fetchJson(`/api/market/${ticker}?timeframe=${encodeURIComponent(timeframe)}`);
}

export function getStrategy(strategyName, ticker, timeframe = '1Y') {
  const separator = ticker.includes('?') ? '&' : '?';
  return fetchJson(
    `/api/strategy/${strategyName}/${ticker}${separator}timeframe=${encodeURIComponent(timeframe)}`
  );
}

export function getMarketOverview() {
  return fetchJson('/api/market-overview');
}

export function getPortfolioEqualWeight() {
  return fetchJson('/api/portfolio/equal-weight');
}

export function getOptimizedPortfolio(method) {
  return fetchJson(`/api/portfolio/${method}`);
}

export async function runAlpha(payload) {
  const response = await fetch(`${API_BASE_URL}/api/alpha/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(
      typeof body?.detail === 'string' ? body.detail : `API request failed: ${response.status}`
    );
  }

  return response.json();
}

export function getQuantAnalytics(ticker, timeframe = '1Y') {
  return fetchJson(`/api/analytics/${ticker}?timeframe=${encodeURIComponent(timeframe)}`);
}

export function getPortfolioOptimizer() {
  return fetchJson('/api/portfolio/optimizer');
}