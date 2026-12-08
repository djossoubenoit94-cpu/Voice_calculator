"""Scientific functions, with explicit angle-unit handling."""
import math


def trig(function: str, value, unit: str = "degrés") -> float:
    x = float(value)
    if unit.lower().startswith("deg"):
        x = math.radians(x)
    funcs = {"sin": math.sin, "cos": math.cos, "tan": math.tan}
    if function not in funcs:
        raise ValueError("Fonction trigonométrique inconnue.")
    if function == "tan" and abs(math.cos(x)) < 1e-12:
        raise ValueError("Tangente non définie pour cet angle.")
    return funcs[function](x)


def logarithm(value, base=None) -> float:
    x = float(value)
    if x <= 0:
        raise ValueError("Le logarithme est défini pour un nombre strictement positif.")
    return math.log(x) if base is None else math.log(x, float(base))


def factorial(value) -> int:
    x = int(value)
    if x < 0 or x != float(value):
        raise ValueError("La factorielle nécessite un entier positif ou nul.")
    return math.factorial(x)


def cube_root(value) -> float:
    x = float(value)
    return math.copysign(abs(x) ** (1 / 3), x)
