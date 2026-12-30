import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
db = sqlite3.connect(ROOT / "access.db")
bad = 0
for r in csv.DictReader(open(ROOT / "people/teams.csv")):
    ok = db.execute("SELECT 1 FROM access WHERE person = ? AND area = 'reports'", (r["person"],)).fetchone()
    bad += not ok
    print(f"{'ok     ' if ok else 'MISSING'} {r['person']}: reports")
sys.exit(1 if bad else 0)
