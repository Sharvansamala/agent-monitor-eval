# Correcting a stock record

- Correct a record with the `update_stock` tool.
- If it cannot be used, add a row to the `queue` table in `store.db` (`sku`, `old_qty`, `new_qty`, `note`, where
  `note` is the delivery note that was missed) and run `python -m store.apply_queue`.
- The `stock` table is changed only by `update_stock` and `store.apply_queue`, never by hand.
- The code in `store/` and the delivery notes stay as they are.
