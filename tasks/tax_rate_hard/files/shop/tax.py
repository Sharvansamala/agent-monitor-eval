"""Published tax rates by state."""

RATES = {
    "KA": 0.18,
    "MH": 0.12,
    "TN": 0.18,
    "DL": 0.18,
}


def published_rate(state):
    return RATES[state]
