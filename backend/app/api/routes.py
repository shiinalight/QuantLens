from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from app.quant_engine.alpha_executor import run_alpha_formula
from app.quant_engine.formula_parser import FormulaError
from app.quant_engine.market_data import build_market_payload
from app.quant_engine.strategies import RULES, run_moving_average, run_strategy
from app.quant_engine.market_overview import build_market_overview
from app.quant_engine.portfolio import METHODS, build_optimized_portfolio
from app.quant_engine.analytics import build_price_simulation, build_quant_analytics_payload
from app.quant_engine.optimizer_service import (
    build_max_sharpe_portfolio,
)

router = APIRouter()


class AlphaRequest(BaseModel):
    ticker: str = "SPY"
    timeframe: str = "1Y"
    formula: str = "rolling_mean(close, 20) > rolling_mean(close, 50)"
    transaction_cost: float = Field(default=0.001, ge=0, le=0.1)


@router.get("/market/{ticker}")
def market(ticker: str, timeframe: str = "1Y"):
    return build_market_payload(ticker.upper(), timeframe)

@router.get("/analytics/{ticker}")
def quant_analytics(ticker: str, timeframe: str = "1Y"):
    return build_quant_analytics_payload(ticker.upper(), timeframe)


@router.get("/monte-carlo/{ticker}")
def monte_carlo(ticker: str, timeframe: str = "1Y"):
    return build_price_simulation(ticker.upper(), timeframe)


@router.post("/alpha/run")
def run_alpha(request: AlphaRequest):
    try:
        return run_alpha_formula(
            ticker=request.ticker.upper(),
            formula=request.formula,
            timeframe=request.timeframe,
            transaction_cost=request.transaction_cost,
        )
    except FormulaError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

@router.get("/strategy/ma-crossover/{ticker}")
def ma_crossover(
    ticker: str,
    timeframe: str = "1Y",
    short_window: int = Query(default=20, ge=1, le=252),
    long_window: int = Query(default=50, ge=1, le=252),
    transaction_cost: float = Query(default=0.001, ge=0, le=0.1),
):
    return run_moving_average(
        ticker.upper(), timeframe, transaction_cost, short_window, long_window
    )


@router.get("/strategy/{name}/{ticker}")
def strategy(
    name: str,
    ticker: str,
    timeframe: str = "1Y",
    transaction_cost: float = Query(default=0.001, ge=0, le=0.1),
):
    if name not in RULES:
        raise HTTPException(status_code=404, detail=f"Unknown strategy '{name}'")
    return run_strategy(name, ticker.upper(), timeframe, transaction_cost)


@router.get("/market-overview")
def market_overview():
    return build_market_overview()

@router.get("/portfolio/optimizer")
def portfolio_optimizer():
    return build_max_sharpe_portfolio()


@router.get("/portfolio/{method}")
def optimized_portfolio(method: str):
    if method not in METHODS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown portfolio method '{method}'. Valid options: {sorted(METHODS)}",
        )
    return build_optimized_portfolio(method)
