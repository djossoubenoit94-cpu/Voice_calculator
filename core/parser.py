"""Parse common French spoken math requests into editable expressions."""
from __future__ import annotations

import re
import unicodedata


def _plain(text: str) -> str:
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text).strip()


def _number_words(text: str) -> str:
    """Convert common individual French number words, preserving 'pour cent'."""
    words = {
        "zero": "0", "un": "1", "une": "1", "deux": "2", "trois": "3", "quatre": "4",
        "cinq": "5", "six": "6", "sept": "7", "huit": "8", "neuf": "9", "dix": "10",
        "onze": "11", "douze": "12", "treize": "13", "quatorze": "14", "quinze": "15",
        "seize": "16", "vingt": "20", "trente": "30", "quarante": "40", "cinquante": "50",
        "soixante": "60", "cent": "100", "mille": "1000",
    }
    # Keep cent untouched after "pour" so percentage phrases remain recognizable.
    for word, value in sorted(words.items(), key=lambda item: -len(item[0])):
        if word == "cent":
            text = re.sub(r"(?<!pour )\bcent\b", value, text)
        else:
            text = re.sub(rf"\b{word}\b", value, text)
    return text


def parse_french(text: str) -> str:
    """Translate supported spoken formulations; reject ambiguous requests."""
    raw = _plain(text).rstrip(" ?!.")
    if not raw:
        raise ValueError("Aucune demande n'a été reconnue.")

    # Preserve the wording for intent detection before removing polite phrases.
    raw = _number_words(raw)
    raw = re.sub(r"\b(?:combien font|combien fait|calcule|calculer|quel est|quelle est|donne moi|s'il te plait|svp|francs?|fcfa|euros?)\b", " ", raw)
    raw = re.sub(r"\b(?:l'article|un article|une article|hors taxes|hors taxe|toutes taxes comprises)\b", " ", raw)

    match = re.search(r"racine carree(?: de)?\s+([0-9]+(?:[.,][0-9]+)?)|racine de\s+([0-9]+(?:[.,][0-9]+)?)", raw)
    if match:
        number = next(group for group in match.groups() if group)
        return f"sqrt({number.replace(',', '.')})"
    match = re.search(r"(?:carre de|au carre)\s+([0-9]+(?:[.,][0-9]+)?)", raw)
    if match: return f"({match.group(1).replace(',', '.')})**2"
    match = re.search(r"cube de\s+([0-9]+(?:[.,][0-9]+)?)", raw)
    if match: return f"({match.group(1).replace(',', '.')})**3"
    match = re.search(r"double de\s+([0-9]+(?:[.,][0-9]+)?)", raw)
    if match: return f"2*{match.group(1).replace(',', '.')}"
    match = re.search(r"triple de\s+([0-9]+(?:[.,][0-9]+)?)", raw)
    if match: return f"3*{match.group(1).replace(',', '.')}"
    match = re.search(r"moitie de\s+([0-9]+(?:[.,][0-9]+)?)", raw)
    if match: return f"{match.group(1).replace(',', '.')}/2"

    # Support several wordings of percentage and VAT requests.
    match = re.search(r"(?:ajoute|ajouter|applique|appliquer|avec)\s+(?:une?\s+)?(?:tva\s+(?:de\s+)?)?([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent).*?(?:a|sur|de)?\s*([0-9][0-9 .]*(?:,[0-9]+)?)", raw)
    if match:
        rate, amount = (part.replace(" ", "").replace(",", ".") for part in match.groups())
        return f"{amount}*(1+{rate}/100)"
    match = re.search(r"(?:retire|retirer|enleve|enlever)\s+(?:une?\s+)?([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent).*?(?:de|sur|a)?\s*([0-9][0-9 .]*(?:,[0-9]+)?)", raw)
    if match:
        rate, amount = (part.replace(" ", "").replace(",", ".") for part in match.groups())
        return f"{amount}*(1-{rate}/100)"
    match = re.search(r"([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent)\s*(?:de|sur)\s*([0-9][0-9 .]*(?:,[0-9]+)?)", raw)
    if match:
        rate, amount = (part.replace(" ", "").replace(",", ".") for part in match.groups())
        return f"({rate}/100)*{amount}"

    # TTC phrase: amount HT and VAT rate are extracted from natural language.
    match = re.search(r"prix ttc.*?([0-9][0-9 .]*(?:,[0-9]+)?).*?(?:tva|taxe).*?([0-9]+(?:[.,][0-9]+)?)\s*(?:%|pour cent)", raw)
    if match:
        amount, rate = (part.replace(" ", "").replace(",", ".") for part in match.groups())
        return f"{amount}*(1+{rate}/100)"

    match = re.search(r"moyenne de\s+(.+)", raw)
    if match:
        numbers = re.findall(r"\d+(?:[.,]\d+)?", match.group(1))
        if numbers:
            normalized = [number.replace(",", ".") for number in numbers]
            return f"({' + '.join(normalized)})/{len(normalized)}"

    # Spoken operator mapping uses word boundaries, avoiding accidental substring replacements.
    raw = re.sub(r"\b(?:multiplie|multiplier|multipliez)\b", " ", raw)
    raw = re.sub(r"\b(?:fois|par)\b", "*", raw)
    raw = re.sub(r"\b(?:plus)\b", "+", raw)
    raw = re.sub(r"\b(?:moins)\b", "-", raw)
    raw = re.sub(r"\b(?:divise|diviser|divisez)\b", "/", raw)
    raw = re.sub(r"\b(?:sur)\b", "/", raw)
    raw = raw.replace("x", "*")
    raw = re.sub(r"\s+", "", raw).replace(",", ".")
    if not re.fullmatch(r"[0-9.+*/()%-]+", raw) or not re.search(r"\d", raw):
        raise ValueError("Demande ambiguë ou non reconnue. Reformulez avec des nombres et une opération précise.")
    return raw
