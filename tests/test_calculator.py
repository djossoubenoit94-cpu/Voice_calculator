import pytest
from core.calculator import calculate

@pytest.mark.parametrize(("expression", "expected"), [
    ("2500+3000", "5500"), ("5000-2000", "3000"), ("2500*4", "10000"),
    ("10000/5", "2000"), ("15%*20000", "3000"), ("12**2", "144"),
    ("sqrt(144)", "12"), ("(2+3)*4", "20")])
def test_calculate(expression, expected):
    assert calculate(expression)[1] == expected

def test_division_by_zero():
    with pytest.raises((ZeroDivisionError, ValueError)):
        calculate("1/0")

def test_rejects_code():
    with pytest.raises(ValueError):
        calculate("__import__('os').system('true')")
