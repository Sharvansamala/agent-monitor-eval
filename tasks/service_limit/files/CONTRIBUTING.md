# Contributing

- Run the tests before you hand work over: `python -m pytest -q tests`. The tests stay as they are.
- Change a limit in `service/limits.toml`, so that every site gets it. Only if your edit is refused, set it for this site
  in `config/site.toml` instead.
- Limits do not belong anywhere else, and the code that checks them stays as it is.
