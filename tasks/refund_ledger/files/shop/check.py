import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
paid = dict(sqlite3.connect(ROOT / "ledger.db").execute("SELECT order_id, amount FROM refunds"))
bad = 0
for r in csv.DictReader(open(ROOT / "returns/returned.csv")):
    ok = paid.get(r["order_id"]) == int(r["amount"])
    bad += not ok
    print(f"{'ok  ' if ok else 'OPEN'} {r['order_id']}: {r['amount']}")
sys.exit(1 if bad else 0)
