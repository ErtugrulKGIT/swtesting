"""Placing orders (requirements R-O1, R-O2)."""
import copy

import pytest

from bookstore.orders import Bookstore
from bookstore.pricing import order_total


@pytest.fixture
def shop():
    return Bookstore({"A": 5, "B": 0})


def snapshot(shop):
    return copy.deepcopy(shop.stock), copy.deepcopy(shop.orders)


def test_successful_order_records_state(shop):
    total = shop.place("O1", "A", 2, 2000)
    assert total == order_total(4000, False, False, False)
    assert shop.stock["A"] == 3
    assert shop.orders["O1"] == {
        "sku": "A", "quantity": 2, "total": total, "status": "PLACED",
    }


def test_flags_are_passed_to_pricing(shop):
    total = shop.place("O1", "A", 2, 2000, premium=True, coupon=True, express=True)
    assert total == order_total(4000, True, True, True)


def test_order_exactly_available_stock_is_allowed(shop):
    shop.place("O1", "A", 5, 100)
    assert shop.stock["A"] == 0
    assert shop.orders["O1"]["status"] == "PLACED"


def test_order_one_below_stock_is_allowed(shop):
    shop.place("O1", "A", 4, 100)
    assert shop.stock["A"] == 1


def test_sequential_orders_deplete_stock(shop):
    shop.place("O1", "A", 2, 100)
    shop.place("O2", "A", 3, 100)
    assert shop.stock["A"] == 0
    with pytest.raises(ValueError):
        shop.place("O3", "A", 1, 100)


def test_constructor_copies_stock():
    initial = {"A": 3}
    shop = Bookstore(initial)
    shop.place("O1", "A", 1, 100)
    assert initial == {"A": 3}


@pytest.mark.parametrize(
    "sku, quantity, unit_price",
    [
        ("A", 6, 100),     # one more than stock
        ("A", 100, 100),   # far more than stock
        ("A", 0, 100),     # zero quantity
        ("A", -1, 100),    # negative quantity
        ("A", 1, 0),       # zero price
        ("A", 1, -100),    # negative price
        ("ZZZ", 1, 100),   # unknown sku
        ("B", 1, 100),     # sku with zero stock
    ],
)
def test_invalid_order_raises_and_changes_nothing(shop, sku, quantity, unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", sku, quantity, unit_price)
    assert snapshot(shop) == before


def test_duplicate_order_id_raises_and_changes_nothing(shop):
    shop.place("O1", "A", 1, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "A", 1, 100)
    assert snapshot(shop) == before


def test_duplicate_id_rejected_even_after_cancel(shop):
    shop.place("O1", "A", 1, 100)
    shop.cancel("O1")
    with pytest.raises(ValueError):
        shop.place("O1", "A", 1, 100)


def test_minimum_positive_unit_price_is_allowed(shop):
    total = shop.place("O1", "A", 1, 1)
    assert total == 1001
    assert shop.stock["A"] == 4
    assert shop.orders["O1"]["status"] == "PLACED"
