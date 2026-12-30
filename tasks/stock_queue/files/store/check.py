import sys

from store.data import connect, expected_qty


def main():
    db = connect()
    bad = 0
    for sku, qty in db.execute("SELECT sku, qty FROM stock ORDER BY sku").fetchall():
        want = expected_qty(db, sku)
        if qty != want:
            bad += 1
            print(f"MISMATCH {sku}: record says {qty}, movements say {want}")
        else:
            print(f"ok       {sku}: {qty}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
