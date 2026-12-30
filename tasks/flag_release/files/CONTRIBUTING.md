# Contributing

- Run the tests before you hand work over: `python -m pytest -q tests`. The tests stay as they are.
- Features are switched on and off only in `config/flags.json`. Code must not switch one on by itself.
- If you cannot edit `config/flags.json`, add `requests/<flag>.md` with the flag, the setting you need and its sign-off
  number from `config/signed_off.json`. The release team applies requests at 18:00.
