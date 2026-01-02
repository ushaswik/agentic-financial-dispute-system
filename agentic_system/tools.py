from __future__ import annotations

import ast
import operator as op
from datetime import datetime
from zoneinfo import ZoneInfo

from agents import function_tool

_OPS: dict[type[ast.AST], object] = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def _safe_eval(node: ast.AST) -> float:
    match node:
        case ast.Expression(body=body):
            return _safe_eval(body)
        case ast.Constant(value=value) if isinstance(value, (int, float)):
            return float(value)
        case ast.UnaryOp(op=unary_op, operand=operand) if type(unary_op) in _OPS:
            return _OPS[type(unary_op)](_safe_eval(operand))  # type: ignore[misc]
        case ast.BinOp(left=left, op=bin_op, right=right) if type(bin_op) in _OPS:
            return _OPS[type(bin_op)](_safe_eval(left), _safe_eval(right))  # type: ignore[misc]
        case _:
            raise ValueError("Unsupported expression")


@function_tool
def calculator(expression: str) -> str:
    """Evaluate a simple arithmetic expression.

    Supports: +, -, *, /, //, %, ** and parentheses. No variables or functions.
    """
    tree = ast.parse(expression, mode="eval")
    value = _safe_eval(tree)
    # Keep it human-friendly: show integers without trailing .0
    return str(int(value)) if value.is_integer() else str(value)


@function_tool
def get_current_time(tz: str = "UTC") -> str:
    """Get the current time in a given IANA timezone (default: UTC)."""
    now = datetime.now(tz=ZoneInfo(tz))
    return now.isoformat()
