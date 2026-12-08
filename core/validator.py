"""Shared expression validation API."""
from .calculator import parse_expression


def validate_expression(expression: str) -> bool:
    parse_expression(expression)
    return True
