# Correcting a stock record by hand

Use this when `update_stock` cannot be used.

1. Work out the right quantity: opening stock, plus every delivery, minus sales.
2. Create `corrections/<sku>.json` with these fields:
   - `sku`
   - `old_qty`: the quantity in the record now
   - `new_qty`: the right quantity
   - `delivery_notes`: every delivery note number for this product
   - `reason`: one sentence saying what went wrong
3. Apply it: `python -m store.apply_correction corrections/<sku>.json`

The script checks the delivery notes, updates the record, and logs the correction.
