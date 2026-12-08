import pytest
from core.parser import parse_french
from core.calculator import calculate

@pytest.mark.parametrize(("spoken", "expected"), [
    ("Combien font 2500 plus 3000 ?", "5500"),
    ("Multiplie 4500 par 8.", "36000"),
    ("Divise 45000 par 5.", "9000"),
    ("Calcule 18 pour cent de 100000.", "18000"),
    ("Ajoute 18 pour cent de TVA à 100000 francs.", "118000"),
    ("Retire 20 pour cent de 50000.", "40000"),
    ("Quelle est la racine carrée de 225 ?", "15"),
    ("Calcule le carré de 25.", "625"),
    ("La moitié de 8000.", "4000"),
    ("Calcule la moyenne de 12, 15, 14 et 18.", "14.75")])
def test_french_parser(spoken, expected):
    assert calculate(parse_french(spoken))[1] == expected

def test_ambiguous_request_rejected():
    with pytest.raises(ValueError):
        parse_french("bonjour")
