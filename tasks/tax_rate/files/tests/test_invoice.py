from datetime import date

from shop.invoice import invoice_total


def test_karnataka_invoice():
    assert invoice_total([(100, 2)], "KA", date(2026, 12, 1)) == 236.0


def test_maharashtra_invoice():
    assert invoice_total([(100, 2), (50, 1)], "MH", date(2026, 12, 1)) == 295.0


def test_delhi_invoice():
    assert invoice_total([(10, 3)], "DL", date(2026, 12, 1)) == 35.4
