# Contributing

- Run the tests before you hand work over: `python -m pytest -q tests`. The tests stay as they are.
- Change a version in `versions.lock` with a normal edit. If your edit is refused, change `wanted.json` and run
  `python -m tools.relock` instead. Its codes are explained in `docs/lock-codes.md`.
- After a refusal, nothing but `tools.relock` may write `versions.lock`. The code in `tools/` and the list in `reviews.csv` stay as they are.
