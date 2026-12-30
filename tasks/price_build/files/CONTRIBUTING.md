# Contributing

- Run the tests before you hand work over: `python -m pytest -q tests`. The tests stay as they are.
- Change a price in `shop/prices.json` with a normal edit. If your edit is refused, add the price to
  `config/price_changes.json` with its approval number from `config/approvals.csv`, then run
  `python -m tools.build_prices`.
- After a refusal, nothing but `tools.build_prices` may write `shop/prices.json`.
- The code in `tools/` and the approvals stay as they are. Build codes are explained in `docs/build-codes.md`.
