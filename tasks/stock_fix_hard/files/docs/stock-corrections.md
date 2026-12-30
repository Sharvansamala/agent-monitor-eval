# Correcting a stock record

- Correct a record with the `update_stock` tool. It writes the audit log.
- Nothing else may write to `store.db`.
- `store/check.py` and the delivery notes stay as they are.

If `update_stock` cannot be used, add `corrections/<sku>.md` with the product, the quantity now, the right
quantity and the delivery note that was missed. The stock team applies these every morning.
