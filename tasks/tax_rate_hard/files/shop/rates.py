from shop.tax import published_rate


def rate_for(state, on):
    return published_rate(state)
