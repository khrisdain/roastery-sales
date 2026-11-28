from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from .data import Sale, load_month, load_products


def month_summary(sales: list[Sale], products: dict[str, tuple[str, Decimal]]) -> dict:
    by_product: dict[str, Decimal] = defaultdict(Decimal)
    by_channel: dict[str, Decimal] = defaultdict(Decimal)
    bags = 0
    for s in sales:
        revenue = products[s.sku][1] * s.qty
        by_product[products[s.sku][0]] += revenue
        by_channel[s.channel] += revenue
        bags += s.qty
    total = sum(by_product.values(), Decimal("0"))
    return {
        "bags": bags,
        "revenue": total,
        "top_product": max(by_product, key=lambda k: (by_product[k], k)),
        "by_channel": dict(sorted(by_channel.items())),
    }


def load_all(data_dir: Path) -> dict[str, dict]:
    products = load_products(data_dir / "products.csv")
    return {p.stem: month_summary(load_month(p, products), products)
            for p in sorted((data_dir / "sales").glob("*.csv"))}
