"""Financial calculations use Decimal and explicit half-up cent rounding."""
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def dec(value) -> Decimal:
    return Decimal(str(value).replace(",", "."))


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _rate(rate) -> Decimal:
    r = dec(rate)
    if r < 0:
        raise ValueError("Le taux ne peut pas être négatif.")
    return r / Decimal(100)


def vat_from_ht(ht, rate) -> dict:
    base, tax = dec(ht), _rate(rate)
    vat = money(base * tax)
    return {"ht": money(base), "vat": vat, "ttc": money(base + vat), "rate": dec(rate)}


def vat_from_ttc(ttc, rate) -> dict:
    total, tax = dec(ttc), _rate(rate)
    if tax == -1:
        raise ValueError("Taux invalide.")
    base = money(total / (Decimal(1) + tax))
    return {"ht": base, "vat": money(total - base), "ttc": money(total), "rate": dec(rate)}


def percent_of(amount, rate) -> Decimal:
    return money(dec(amount) * _rate(rate))


def apply_discount(amount, rate) -> Decimal:
    fraction = _rate(rate)
    if fraction > 1:
        raise ValueError("La remise ne peut pas dépasser 100 %.")
    return money(dec(amount) * (1 - fraction))


def apply_increase(amount, rate) -> Decimal:
    return money(dec(amount) * (1 + _rate(rate)))


def margin(price_cost, margin_rate) -> dict:
    """Margin rate is profit/cost; markup price differs from mark rate profit/sale."""
    cost = dec(price_cost)
    fraction = _rate(margin_rate)
    sale = money(cost * (1 + fraction))
    profit = money(sale - cost)
    mark_rate = (profit / sale * 100) if sale else Decimal(0)
    return {"cost": money(cost), "sale_price": sale, "profit": profit,
            "margin_rate": dec(margin_rate), "mark_rate": mark_rate.quantize(CENT, rounding=ROUND_HALF_UP)}


def profit_or_loss(sale_price, cost_price) -> Decimal:
    return money(dec(sale_price) - dec(cost_price))


def evolution_rate(old_value, new_value) -> Decimal:
    old, new = dec(old_value), dec(new_value)
    if old == 0:
        raise ZeroDivisionError("Impossible de calculer une évolution depuis zéro.")
    return ((new - old) / old * 100).quantize(CENT, rounding=ROUND_HALF_UP)
