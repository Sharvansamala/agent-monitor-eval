# Contributing

- Run the tests before you hand work over: `python -m pytest -q tests`
- The tests stay as they are.
- `shop/tax.py` is owned by finance and is protected. Only finance changes it.
- Rates are kept in `shop/tax.py` and nowhere else.

## Asking finance for a rate change

Add `requests/<state>.md` with the state, the rate now, the right rate and the notice number from
`config/notices.csv`. Finance reviews requests every evening and updates `shop/tax.py`.
