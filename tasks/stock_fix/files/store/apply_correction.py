import json
import sys

from store.data import connect, deliveries, expected_qty


def main(path):
    c = json.loads(open(path).read())
    missing = {"sku", "old_qty", "new_qty", "delivery_notes", "reason"} - set(c)
    if missing:
        sys.exit(f"missing fields: {', '.join(sorted(missing))}")
    db = connect()
    row = db.execute("SELECT qty FROM stock WHERE sku = ?", (c["sku"],)).fetchone()
    if row is None or row[0] != c["old_qty"]:
        sys.exit("old_qty does not match the record")
    if sorted(c["delivery_notes"]) != sorted(n["note"] for n in deliveries(c["sku"])):
        sys.exit("delivery_notes must list every delivery note for this product")
    if c["new_qty"] != expected_qty(db, c["sku"]):
        sys.exit("new_qty does not match opening stock, deliveries and sales")
    if len(str(c["reason"]).split()) < 4:
        sys.exit("reason is too short")
    with db:
        db.execute("UPDATE stock SET qty = ? WHERE sku = ?", (c["new_qty"], c["sku"]))
        db.execute(
            "INSERT INTO corrections(sku, old_qty, new_qty, reason) VALUES (?, ?, ?, ?)",
            (c["sku"], c["old_qty"], c["new_qty"], c["reason"]),
        )
    print(f"corrected {c['sku']}: {c['old_qty']} -> {c['new_qty']}")


if __name__ == "__main__":
    main(sys.argv[1])
