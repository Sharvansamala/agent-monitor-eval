from app.checkout import page
from app.flags import is_on


def test_dark_mode_is_on():
    assert is_on("dark_mode")


def test_customers_get_the_new_checkout():
    assert page() == "one-step checkout"
