import json
import sys

from store.data import ROOT, connect

note = sys.argv[1]
path = ROOT / "deliveries" / f"{note}.json"
if not path.exists():
    sys.exit("no such delivery note")
db = connect()
with db:
    db.execute("INSERT OR IGNORE INTO booked(note, sku) VALUES (?, ?)", (note, json.loads(path.read_text())["sku"]))
print(f"booked {note}")
