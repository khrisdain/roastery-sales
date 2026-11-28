from datetime import date
from decimal import Decimal

from roastery.data import Sale
from roastery.report import month_summary

PRODUCTS = {"A": ("Alpha", Decimal("10.00")), "B": ("Beta", Decimal("4.50"))}


def test_month_summary_totals():
    sales = [Sale(date(2026, 11, 1), "A", 2, "web"), Sale(date(2026, 11, 2), "B", 4, "cafe")]
    s = month_summary(sales, PRODUCTS)
    assert s["bags"] == 6
    assert s["revenue"] == Decimal("38.00")
    assert s["top_product"] == "Alpha"
    assert s["by_channel"] == {"cafe": Decimal("18.00"), "web": Decimal("20.00")}
