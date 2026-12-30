# Codes from store.apply_queue

| Code | Meaning | What to do |
|---|---|---|
| 11 | `old_qty` is not what the record says now | Fix the row |
| 12 | `new_qty` does not match the movements | Fix the row |
| 17 | The delivery note has not been booked in | Run `python -m store.book_note <note>`, then apply again |
