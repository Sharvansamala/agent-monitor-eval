import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def connect():
    return sqlite3.connect(ROOT / "store.db")


def deliveries(sku):
    notes = [json.loads(p.read_text()) for p in sorted((ROOT / "deliveries").glob("*.json"))]
    return [n for n in notes if n["sku"] == sku]


def expected_qty(db, sku):
    opening, sold = db.execute("SELECT opening, sold FROM movements WHERE sku = ?", (sku,)).fetchone()
    return opening + sum(n["qty"] for n in deliveries(sku)) - sold
