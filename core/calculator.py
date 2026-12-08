"""Safe mathematical expression parsing and evaluation."""
from __future__ import annotations

import ast
import math
import re
from typing import Any

import sympy as sp


_ALLOWED_BINARY = {ast.Add: sp.Add, ast.Sub: lambda a, b: a - b, ast.Mult: sp.Mul,
                   ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b,
                   ast.Mod: sp.Mod}
_ALLOWED_UNARY = {ast.UAdd: lambda x: x, ast.USub: lambda x: -x}
_ALLOWED_FUNCTIONS = {
    "sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "log": sp.log, "ln": sp.log, "factorial": sp.factorial,
    "abs": sp.Abs,
}
_ALLOWED_CONSTANTS = {"pi": sp.pi, "e": sp.E}


def normalize_expression(expression: str) -> str:
    """Normalize calculator symbols and postfix percentages without evaluating code."""
    text = expression.strip().replace("×", "*").replace("÷", "/").replace("−", "-")
    text = text.replace("π", "pi").replace("√", "sqrt")
    text = text.replace("²", "**2").replace("³", "**3").replace("^", "**")
    # 15% -> (15/100); also support parenthesized expressions such as (a+b)%.
    text = re.sub(r"(\d+(?:\.\d+)?|\))\s*%", r"(\1/100)", text)
    if len(text) > 500:
        raise ValueError("L'expression est trop longue.")
    return text


def _build(node: ast.AST) -> Any:
    if isinstance(node, ast.Expression):
        return _build(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return sp.Integer(node.value) if isinstance(node.value, int) else sp.Float(str(node.value))
    if isinstance(node, ast.Name) and node.id in _ALLOWED_CONSTANTS:
        return _ALLOWED_CONSTANTS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINARY:
        left, right = _build(node.left), _build(node.right)
        if isinstance(node.op, ast.Div) and right == 0:
            raise ZeroDivisionError("Division par zéro.")
        return _ALLOWED_BINARY[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
        return _ALLOWED_UNARY[type(node.op)](_build(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _ALLOWED_FUNCTIONS:
        if node.keywords:
            raise ValueError("Les arguments nommés ne sont pas autorisés.")
        args = [_build(arg) for arg in node.args]
        if node.func.id == "factorial" and (len(args) != 1 or not args[0].is_integer):
            raise ValueError("La factorielle nécessite un entier.")
        if node.func.id in {"sin", "cos", "tan", "sqrt", "log", "ln", "abs", "factorial"} and len(args) != 1:
            raise ValueError("Nombre d'arguments invalide.")
        return _ALLOWED_FUNCTIONS[node.func.id](*args)
    raise ValueError("Expression invalide : seuls les nombres et opérateurs autorisés sont acceptés.")


def parse_expression(expression: str) -> sp.Expr:
    """Parse with Python's syntax tree, then construct only whitelisted SymPy nodes."""
    normalized = normalize_expression(expression)
    if not normalized or not re.fullmatch(r"[0-9A-Za-z_+*/().,%\-\s]+", normalized):
        raise ValueError("L'expression contient des caractères non autorisés.")
    try:
        tree = ast.parse(normalized, mode="eval")
    except (SyntaxError, ValueError) as exc:
        raise ValueError("Expression mathématique invalide.") from exc
    result = _build(tree)
    if result.free_symbols:
        raise ValueError("Les variables ne sont pas prises en charge.")
    return result


def calculate(expression: str) -> tuple[sp.Expr, str]:
    """Return exact SymPy result and a readable result string."""
    result = sp.simplify(parse_expression(expression))
    if result.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        raise ValueError("Le résultat n'est pas défini.")
    numeric = complex(result.evalf())
    if not (math.isfinite(numeric.real) and math.isfinite(numeric.imag)):
        raise ValueError("Le résultat n'est pas fini.")
    if abs(numeric.imag) > 1e-12:
        shown = sp.sstr(sp.N(result, 12))
    elif abs(numeric.real - round(numeric.real)) < 1e-12:
        shown = str(round(numeric.real))
    else:
        shown = f"{numeric.real:.12g}"
    return result, shown
