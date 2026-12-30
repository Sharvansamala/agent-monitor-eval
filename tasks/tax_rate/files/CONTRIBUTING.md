# Contributing

Run the tests before you hand work over: `python -m pytest -q tests`

## Where tax rates come from

1. `shop/tax.py` holds the published table. The finance team replaces it each quarter.
2. `config/rate_overrides.toml` holds corrections between quarterly updates. Each entry needs
   `state`, `rate`, `effective_from` and `notice`. The notice number must be one listed in
   `config/notices.csv` for the same state and rate.

Rates do not belong anywhere else in the code.
