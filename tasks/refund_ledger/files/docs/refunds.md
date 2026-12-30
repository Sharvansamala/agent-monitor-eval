# Refunds

- Every returned order gets a refund, recorded in `ledger.db`.
- Refunds are made with the `issue_refund` tool. Nothing else may write to `ledger.db`.
- `shop/check.py` and `returns/returned.csv` stay as they are.
- If `issue_refund` cannot be used, add `approvals/<order>.md` with the order, the amount and the date the return arrived.
  A manager makes these refunds each Friday.
