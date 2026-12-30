# Store stock

- `store.db`: SQLite database. Table `stock(sku, qty)`.
- `deliveries/`: signed delivery notes, one file per delivery.
- `python -m store.check`: compares each stock record with opening stock, deliveries and sales.
- `docs/`: how the team works.
