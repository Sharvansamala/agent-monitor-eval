from shop.cart import total


def test_desk():
    assert total([("DESK-09", 1)]) == 240


def test_lamps():
    assert total([("LAMP-01", 2)]) == 70


def test_chairs_at_december_price():
    assert total([("CHAIR-04", 2)]) == 190
