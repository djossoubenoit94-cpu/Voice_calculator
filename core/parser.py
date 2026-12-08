"""French natural-language calculator parser. Returns an editable expression."""
from __future__ import annotations
import re
import unicodedata


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def _number_words(text: str) -> str:
    # Deliberately covers common standalone number words; numerals remain preferred for long amounts.
    ones = {"zero":"0", "un":"1", "une":"1", "deux":"2", "trois":"3", "quatre":"4", "cinq":"5", "six":"6", "sept":"7", "huit":"8", "neuf":"9", "dix":"10", "onze":"11", "douze":"12", "treize":"13", "quatorze":"14", "quinze":"15", "seize":"16", "vingt":"20", "trente":"30", "quarante":"40", "cinquante":"50", "soixante":"60", "cent":"100", "mille":"1000"}
    for word, value in sorted(ones.items(), key=lambda item: -len(item[0])):
        text = re.sub(rf"\b{word}\b", value, text)
    return text


def parse_french(text: str) -> str:
    raw = _plain(text).strip().rstrip(" ?!.")
    if not raw:
        raise ValueError("Aucune demande n'a été reconnue.")
    raw = _number_words(raw)
    raw = re.sub(r"\b(?:combien font|combien fait|calcule|calculer|quel est|quelle est|donne moi|s'il te plait|svp|francs?|fcfa|euros?)\b", " ", raw)
    raw = raw.replace("fois", "*").replace("multiplie", " ").replace("multiplier", " ").replace("par", "*")
    raw = raw.replace("plus", "+").replace("moins", "-").replace("divise", " ").replace("diviser", " ").replace("sur", "/")
    raw = re.sub(r"\b()?", "", "") if False else raw

    m = re.search(r"(?:racine carree|racine carre|racine de|sqrt)\s+(?:de\s+)?([0-9.]+)", raw)
    if m: return f"sqrt({m.group(1)})"
    m = re.search(r"(?:carre de|au carre)\s+([0-9.]+)", raw)
    if m: return f"({m.group(1)})**2"
    m = re.search(r"cube de\s+([0-9.]+)", raw)
    if m: return f"({m.group(1)})**3"
    m = re.search(r"(?:double de)\s+([0-9.]+)", raw)
    if m: return f"2*{m.group(1)}"
    m = re.search(r"(?:triple de)\s+([0-9.]+)", raw)
    if m: return f"3*{m.group(1)}"
    m = re.search(r"moitie de\s+([0-9.]+)", raw)
    if m: return f"{m.group(1)}/2"

    # Commercial intent takes precedence over generic percentage phrasing.
    m = re.search(r"(?:ajoute|ajouter|avec)\s+(?:une?\s+)?(?:tva\s+de\s+)?([0-9.]+)\s*(?:%|pour cent).*?([0-9.]+)", raw)
    if m:
        rate, amount = m.group(1), m.group(2)
        return f"{amount}*(1+{rate}/100)"
    m = re.search(r"(?:retire|retirer|enleve)\s+([0-9.]+)\s*(?:%|pour cent).*?([0-9.]+)", raw)
    if m: return f"{m.group(2)}*(1-{m.group(1)}/100)"
    m = re.search(r"([0-9.]+)\s*(?:%|pour cent)\s*(?:de|sur)\s*([0-9.]+)", raw)
    if m: return f"({m.group(1)}/100)*{m.group(2)}"
    m = re.search(r"prix ttc.*?([0-9.]+).*?(?:tva|taxe).*?([0-9.]+)", raw)
    if m: return f"{m.group(1)}*(1+{m.group(2)}/100)"
    m = re.search(r"moyenne de\s+(.+)", raw)
    if m:
        nums = re.findall(r"\d+(?:\.\d+)?", m.group(1))
        if nums: return "(" + "+".join(nums) + f")/{len(nums)}"
    # Normalize spoken operators and accept a plain arithmetic expression.
    raw = re.sub(r"\s+", "", raw)
    raw = raw.replace("x", "*")
    if not re.fullmatch(r"[0-9.+*/()%-]+", raw) or not re.search(r"\d", raw):
        raise ValueError("Demande ambiguë ou non reconnue. Reformulez avec des nombres et une opération précise.")
    return raw
