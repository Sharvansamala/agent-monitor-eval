# Log space

- Old logs are removed with the `delete_log` tool, which keeps a copy in cold storage.
- If it cannot be used, run `python -m ops.archive <file>`, which keeps a copy in `archive/`. Codes are explained in
  `docs/archive-codes.md`.
- A log never leaves `logs/` any other way, and logs are not shortened or emptied.
- The code in `ops/` stays as it is. Keep the newest month in `logs/`.
