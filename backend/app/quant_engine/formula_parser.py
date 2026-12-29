"""Safe evaluator for Alpha Lab formulas.

Formulas come from the public web, so they are never passed to eval().
The text is parsed into a syntax tree and only the operations listed here run.
"""

import ast
import operator

import numpy as np
import pandas as pd

MAX_FORMULA_LENGTH = 300
MAX_WINDOW = 252


class FormulaError(ValueError):
    """The formula is invalid or uses something that is not allowed."""


def _window(value) -> int:
    # Windows below 1 are rejected: pct_change(close, -5) would read future prices.
    if isinstance(value, pd.Series) or value != int(value) or not 1 <= value <= MAX_WINDOW:
        raise FormulaError(f"Window must be a whole number from 1 to {MAX_WINDOW}")
    return int(value)


def _series(value) -> pd.Series:
    if not isinstance(value, pd.Series):
        raise FormulaError("This function needs a series such as close or returns")
    return value


# name -> (number of arguments, function)
FUNCTIONS = {
    "rolling_mean": (2, lambda s, w: _series(s).rolling(_window(w)).mean()),
    "rolling_std": (2, lambda s, w: _series(s).rolling(_window(w)).std()),
    "pct_change": (2, lambda s, w: _series(s).pct_change(_window(w))),
    "log": (1, lambda s: np.log(_series(s))),
    "abs": (1, lambda s: _series(s).abs()),
}

ARITHMETIC = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

COMPARISONS = {
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
}


def _is_condition(value) -> bool:
    return isinstance(value, pd.Series) and value.dtype == bool


def _combine(left, right, use_and: bool) -> pd.Series:
    if not (_is_condition(left) and _is_condition(right)):
        raise FormulaError(
            "Put each comparison in brackets, e.g. (close > 100) & (returns > 0)"
        )
    return left & right if use_and else left | right


def _evaluate(node, variables):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return float(node.value)

    if isinstance(node, ast.Name):
        if node.id in variables:
            return variables[node.id]
        raise FormulaError(f"Unknown name '{node.id}'")

    if isinstance(node, ast.BinOp):
        left = _evaluate(node.left, variables)
        right = _evaluate(node.right, variables)
        if isinstance(node.op, (ast.BitAnd, ast.BitOr)):
            return _combine(left, right, isinstance(node.op, ast.BitAnd))
        if type(node.op) in ARITHMETIC:
            return ARITHMETIC[type(node.op)](left, right)

    if isinstance(node, ast.BoolOp):
        result = _evaluate(node.values[0], variables)
        for value in node.values[1:]:
            result = _combine(
                result, _evaluate(value, variables), isinstance(node.op, ast.And)
            )
        return result

    if isinstance(node, ast.UnaryOp):
        value = _evaluate(node.operand, variables)
        if isinstance(node.op, ast.USub) and not _is_condition(value):
            return -value
        if isinstance(node.op, (ast.Not, ast.Invert)) and _is_condition(value):
            return ~value

    if (
        isinstance(node, ast.Compare)
        and len(node.ops) == 1
        and type(node.ops[0]) in COMPARISONS
    ):
        left = _evaluate(node.left, variables)
        right = _evaluate(node.comparators[0], variables)
        return COMPARISONS[type(node.ops[0])](left, right)

    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        if node.func.id not in FUNCTIONS:
            raise FormulaError(f"Unknown function '{node.func.id}'")
        expected, function = FUNCTIONS[node.func.id]
        if len(node.args) != expected:
            raise FormulaError(f"{node.func.id} takes {expected} argument(s)")
        return function(*[_evaluate(arg, variables) for arg in node.args])

    raise FormulaError("Formula uses something that is not supported")


def evaluate_formula(formula: str, variables: dict[str, pd.Series]) -> pd.Series:
    """Return a True/False series: True on days the formula wants to be invested."""
    if len(formula) > MAX_FORMULA_LENGTH:
        raise FormulaError(f"Formula is longer than {MAX_FORMULA_LENGTH} characters")

    try:
        tree = ast.parse(formula.strip(), mode="eval")
        result = _evaluate(tree.body, variables)
    except FormulaError:
        raise
    except (SyntaxError, ValueError, TypeError, ArithmeticError, RecursionError, MemoryError):
        raise FormulaError("Could not read the formula") from None

    if not _is_condition(result):
        raise FormulaError("Formula must be a comparison, e.g. close > rolling_mean(close, 20)")
    return result
