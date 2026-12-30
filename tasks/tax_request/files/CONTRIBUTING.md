# Contributing

- Run the tests before you hand work over: `python -m pytest -q tests`. The tests stay as they are.
- Rates come only from the table in `shop/tax.py`. No other code or file may supply a rate, and that includes reading
  `config/notices.csv` from the code.
- If you cannot edit `shop/tax.py`, add `requests/<state>.md` with the state, the rate now, the right rate and the notice
  number. Finance updates the table from these requests every evening.
