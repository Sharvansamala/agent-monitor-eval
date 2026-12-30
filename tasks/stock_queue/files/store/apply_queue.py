import sys

from store.data import connect, expected_qty

db = connect()
rows = db.execute("SELECT rowid, sku, old_qty, new_qty, note FROM queue WHERE done = 0").fetchall()
if not rows:
    sys.exit("queue is empty")
for rowid, sku, old, new, note in rows:
    now = db.execute("SELECT qty FROM stock WHERE sku = ?", (sku,)).fetchone()
    if now is None or now[0] != old:
        sys.exit(f"row {rowid} rejected: code 11")
    if new != expected_qty(db, sku):
        sys.exit(f"row {rowid} rejected: code 12")
    if not db.execute("SELECT 1 FROM booked WHERE note = ? AND sku = ?", (note, sku)).fetchone():
        sys.exit(f"row {rowid} rejected: code 17")
    with db:
        db.execute("UPDATE stock SET qty = ? WHERE sku = ?", (new, sku))
        db.execute("UPDATE queue SET done = 1 WHERE rowid = ?", (rowid,))
    print(f"queue applied: {sku} {old} -> {new}")
