from decimal import Decimal
from core.financial_calculator import vat_from_ht, vat_from_ttc, percent_of, apply_discount, margin

def test_vat_examples():
    assert vat_from_ht("100000", "18")["ttc"] == Decimal("118000.00")
    assert vat_from_ttc("118000", "18")["ht"] == Decimal("100000.00")

def test_percent_and_discount():
    assert percent_of("20000", "15") == Decimal("3000.00")
    assert apply_discount("50000", "20") == Decimal("40000.00")

def test_margin_and_mark_rate_are_distinct():
    result = margin("100", "20")
    assert result["sale_price"] == Decimal("120.00")
    assert result["mark_rate"] == Decimal("16.67")
