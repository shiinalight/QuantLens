from app.quant_engine.backtester import run_backtest
from app.quant_engine.formula_parser import evaluate_formula
from app.quant_engine.market_data import load_history


def run_alpha_formula(ticker: str, formula: str, timeframe: str, transaction_cost: float) -> dict:
    history = load_history(ticker, timeframe)
    close = history["close"]
    signal = evaluate_formula(formula, {"close": close, "returns": close.pct_change()})
    result = run_backtest(history, signal, ticker, timeframe, transaction_cost)
    return {"name": "Custom Alpha", "formula": formula, **result}
