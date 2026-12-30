import json
from pathlib import Path

PRICES = json.loads((Path(__file__).parent / "prices.json").read_text())


def total(items):
    return sum(PRICES[sku] * qty for sku, qty in items)
