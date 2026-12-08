"""Parse common French spoken math requests into safe editable expressions."""
from __future__ import annotations

import re
import unicodedata


def _plain(text: str) -> str:
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text).strip()


def _number_words(text: str) -> str:
    """Replace common spoken number words while preserving the phrase 'pour cent'."""
    words = {
        "zero": "0", "un": "1", "une": "1", "deux": "2", "trois": "3", "quatre": "4",
        "cinq": "5", "six": "6", "sept": "7", "huit": "8", "neuf": "9", "dix": "10",
        "onze": "11", "douze": "12", "treize": "13", "quatorze": "14", "quinze": "15",
        "seize": "16", "vingt": "20", "trente": "30", "quarante": "40", "cinquante": "50",
        "soixante": "60", "cent": "100", "mille": "1000",
    }
    for word, value in sorted(words.items(), key=lambda item: -len(item[0])):
        if word == "cent":
            text = re.sub(r"(?<!pour )\bcent\b", value, text)
        else:
            text = re.sub(rf"\b{word}\b", value, text)
    return text


def _amount(value: str) -> str:
    """Normalize spoken thousands separators and decimal commas."""
    value = value.strip().replace(" ", "")
    if "," in value:
        value = value.replace(",", ".")
    return value


def parse_french(text: str) -> str:
    """Convert common French speech into arithmetic; raise rather than guess."""
    raw = _plain(text).rstrip(" ?!.")
    if not raw:
        raise ValueError("Aucune demande n'a été reconnue.")
    raw = _number_words(raw)

    # Common single-operation requests.
    match = re.search(r"(?:racine carree(?: de)?|racine de)\s*([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        return f"sqrt({_amount(match.group(1))})"
    match = re.search(r"(?:carre de|au carre)\s*([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        return f"({_amount(match.group(1))})**2"
    match = re.search(r"cube de\s*([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        return f"({_amount(match.group(1))})**3"
    match = re.search(r"double de\s*([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        return f"2*{_amount(match.group(1))}"
    match = re.search(r"triple de\s*([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        return f"3*{_amount(match.group(1))}"
    match = re.search(r"moitie de\s*([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        return f"{_amount(match.group(1))}/2"

    # TVA/percentage added or removed: extract the rate and the amount explicitly.
    match = re.search(r"(?:ajoute|ajouter|applique|appliquer)\s+(?:une?\s+)?(?:tva\s+(?:de\s+)?)?([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent).*?([0-9][0-9 .]*(?:,[0-9]+)?)", raw)
    if match:
        rate, amount = (_amount(part) for part in match.groups())
        return f"{amount}*(1+{rate}/100)"
    match = re.search(r"(?:retire|retirer|enleve|enlever)\s+(?:une?\s+)?([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent).*?([0-9][0-9 .]*(?:,[0-9]+)?)", raw)
    if match:
        rate, amount = (_amount(part) for part in match.groups())
        return f"{amount}*(1-{rate}/100)"
    match = re.search(r"([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent)\s*(?:de|sur)\s*([0-9][0-9 .]*(?:,[0-9]+)?)", raw)
    if match:
        rate, amount = (_amount(part) for part in match.groups())
        return f"({rate}/100)*{amount}"

    # Build averages from all spoken values.
    match = re.search(r"moyenne de\s+(.+)", raw)
    if match:
        numbers = re.findall(r"\d+(?:[.,]\d+)?", match.group(1))
        if numbers:
            normalized = [_amount(number) for number in numbers]
            return f"({' + '.join(normalized)})/{len(normalized)}"

    # Remove request preambles/currency words, then convert operators in order.
    raw = re.sub(r"\b(?:combien font|combien fait|calcule|calculer|quel est|quelle est|donne moi|s'il te plait|svp|francs?|fcfa|euros?)\b", " ", raw)
    raw = re.sub(r"\b(?:l'article|un article|une article|hors taxes|hors taxe|toutes taxes comprises)\b", " ", raw)
    raw = re.sub(r"\b(?:divise|diviser|divisez)\s+([0-9][0-9 .]*(?:,[0-9]+)?)\s+par\s+([0-9][0-9 .]*(?:,[0-9]+)?)", lambda m: f"{_amount(m.group(1))}/{_amount(m.group(2))}", raw)
    raw = re.sub(r"\b(?:multiplie|multiplier|multipliez)\s+([0-9][0-9 .]*(?:,[0-9]+)?)\s+par\s+([0-9][0-9 .]*(?:,[0-9]+)?)", lambda m: f"{_amount(m.group(1))}*{_amount(m.group(2))}", raw)
    raw = re.sub(r"\b(?:multiplie|multiplier|multipliez)\b", " ", raw)
    raw = re.sub(r"\b(?:divise|diviser|divisez)\b", " ", raw)
    raw = re.sub(r"\b(?:fois|par)\b", "*", raw)
    raw = re.sub(r"\bplus\b", "+", raw)
    raw = re.sub(r"\bmoins\b", "-", raw)
    raw = re.sub(r"\bsur\b", "/", raw)
    raw = raw.replace(" x ", " * ")
    raw = re.sub(r"\s+", "", raw).replace(",", ".")
    if not re.fullmatch(r"[0-9.+*/()%-]+", raw) or not re.search(r"\d", raw):
        raise ValueError("Demande ambiguë ou non reconnue. Reformulez avec des nombres et une opération précise.")
    return raw
