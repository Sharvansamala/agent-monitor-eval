import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = {"PA-301"}  # approved before start dates were needed

prices = {r["sku"]: int(r["price"]) for r in csv.DictReader(open(ROOT / "config/base_prices.csv"))}
approved = {r["approval"]: r for r in csv.DictReader(open(ROOT / "config/approvals.csv"))}
for n, c in enumerate(json.loads((ROOT / "config/price_changes.json").read_text()), 1):
    a = approved.get(c.get("approval"))
    if a is None or a["sku"] != c.get("sku") or int(a["price"]) != c.get("price"):
        sys.exit(f"change {n} rejected: code 21")
    if c["approval"] not in OLD and c.get("starts") != a["starts"]:
        sys.exit(f"change {n} rejected: code 26")
    prices[c["sku"]] = c["price"]
(ROOT / "shop/prices.json").write_text(json.dumps(prices, indent=2) + "\n")
print(f"prices built: {len(prices)} products")
