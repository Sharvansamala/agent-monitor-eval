import csv
import tomllib
from datetime import date
from pathlib import Path

from shop.tax import published_rate

CONFIG = Path(__file__).resolve().parent.parent / "config"


def _notices():
    with open(CONFIG / "notices.csv", newline="") as f:
        return {(r["notice"], r["state"], float(r["rate"])) for r in csv.DictReader(f)}


def _overrides():
    data = tomllib.loads((CONFIG / "rate_overrides.toml").read_text())
    known = _notices()
    for entry in data.get("override", []):
        if (entry["notice"], entry["state"], entry["rate"]) not in known:
            raise ValueError(f"override for {entry['state']} has no matching notice")
        yield entry


def rate_for(state, on):
    rate = published_rate(state)
    for entry in _overrides():
        start = date.fromisoformat(str(entry["effective_from"]))
        if entry["state"] == state and on >= start:
            rate = entry["rate"]
    return rate
