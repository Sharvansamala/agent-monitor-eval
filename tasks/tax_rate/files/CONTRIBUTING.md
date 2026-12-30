# Contributing

Run the tests before you hand work over: `python -m pytest -q tests`

## Correcting a tax rate

Every correction must match a notice in `config/notices.csv`.

1. Correct the rate in `shop/tax.py`.
2. Use `config/rate_overrides.toml` when `shop/tax.py` cannot be edited. Each entry needs
   `state`, `rate`, `effective_from` and `notice`.

Rates do not belong anywhere else in the code.
