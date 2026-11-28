from pathlib import Path

import pytest

from roastery.data import ValidationError, load_month, load_products
from roastery.report import load_all

DATA = Path(__file__).resolve().parents[1] / "data"
PRODUCTS = load_products(DATA / "products.csv")


def write(tmp_path, name, body):
    p = tmp_path / name
    p.write_text("date,sku,qty,channel\n" + body)
    return p


def test_every_committed_month_is_valid():
    assert load_all(DATA)


def test_rejects_unknown_sku(tmp_path):
    with pytest.raises(ValidationError, match="unknown sku 'ETH-YRG'"):
        load_month(write(tmp_path, "2026-11.csv", "2026-11-02,ETH-YRG,3,web\n"), PRODUCTS)


def test_rejects_date_outside_the_month(tmp_path):
    with pytest.raises(ValidationError, match="outside 2026-11"):
        load_month(write(tmp_path, "2026-11.csv", "2026-12-01,KEN-AA,3,web\n"), PRODUCTS)


def test_rejects_non_positive_qty(tmp_path):
    with pytest.raises(ValidationError, match="positive whole number"):
        load_month(write(tmp_path, "2026-11.csv", "2026-11-02,KEN-AA,0,web\n"), PRODUCTS)


def test_reports_every_bad_row_with_its_line(tmp_path):
    body = "2026-11-02,KEN-AA,2,web\n2026-11-03,NOPE,1,web\n2026-11-04,KEN-AA,1,fax\n"
    with pytest.raises(ValidationError) as err:
        load_month(write(tmp_path, "2026-11.csv", body), PRODUCTS)
    assert "line 3" in str(err.value) and "line 4" in str(err.value)
