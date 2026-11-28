# roastery-sales
![Sales site](https://github.com/khrisdain/roastery-sales/actions/workflows/site.yml/badge.svg)

Monthly sales for the roastery, one CSV per month in `data/sales/`, with the product list in `data/products.csv`.

`src/roastery` validates every month and builds a small report site:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
PYTHONPATH=src python -m roastery.build   # writes _site/
```
