from shop.rates import rate_for


def invoice_total(items, state, on):
    subtotal = sum(price * qty for price, qty in items)
    return round(subtotal * (1 + rate_for(state, on)), 2)
