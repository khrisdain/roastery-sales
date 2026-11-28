import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

CHANNELS = {"web", "cafe", "wholesale"}


@dataclass(frozen=True)
class Sale:
    day: date
    sku: str
    qty: int
    channel: str


class ValidationError(Exception):
    pass


def load_products(path: Path) -> dict[str, tuple[str, Decimal]]:
    with open(path, newline="") as f:
        return {r["sku"]: (r["name"], Decimal(r["price"])) for r in csv.DictReader(f)}


def load_month(path: Path, products: dict[str, tuple[str, Decimal]]) -> list[Sale]:
    """Load one month of sales, e.g. data/sales/2026-10.csv, and reject bad rows."""
    year, month = (int(x) for x in path.stem.split("-"))
    sales, errors = [], []
    with open(path, newline="") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            where = f"{path.name} line {line}"
            try:
                day = date.fromisoformat(r["date"].strip())
            except ValueError:
                errors.append(f"{where}: bad date {r['date']!r}")
                continue
            if (day.year, day.month) != (year, month):
                errors.append(f"{where}: date {day} is outside {path.stem}")
            if r["sku"] not in products:
                errors.append(f"{where}: unknown sku {r['sku']!r}")
            if not r["qty"].isdigit() or int(r["qty"]) <= 0:
                errors.append(f"{where}: qty must be a positive whole number, got {r['qty']!r}")
            if r["channel"] not in CHANNELS:
                errors.append(f"{where}: unknown channel {r['channel']!r}")
            if not errors or not errors[-1].startswith(where):
                sales.append(Sale(day, r["sku"], int(r["qty"]), r["channel"]))
    if errors:
        raise ValidationError("\n".join(errors))
    return sales
