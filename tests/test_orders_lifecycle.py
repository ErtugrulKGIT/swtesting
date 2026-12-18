"""Order lifecycle tests for requirements R-O3 through R-O6."""
import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    shop = Bookstore({"A": 5})
    shop.place("O1", "A", 2, 100)
    return shop


def snapshot(shop):
    return copy.deepcopy(shop.stock), copy.deepcopy(shop.orders)


def test_ship_placed_order(shop):
    stock = shop.stock.copy()
    shop.ship("O1")
    assert shop.orders["O1"]["status"] == "SHIPPED"
    assert shop.stock == stock


def test_cancel_placed_order_restores_stock(shop):
    shop.cancel("O1")
    assert shop.orders["O1"]["status"] == "CANCELLED"
    assert shop.stock == {"A": 5}


def test_ship_shipped_order_raises(shop):
    shop.ship("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.ship("O1")
    assert snapshot(shop) == before


def test_cancel_shipped_order_raises(shop):
    shop.ship("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.cancel("O1")
    assert snapshot(shop) == before


def test_ship_cancelled_order_raises(shop):
    shop.cancel("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.ship("O1")
    assert snapshot(shop) == before


def test_cancel_cancelled_order_raises(shop):
    shop.cancel("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.cancel("O1")
    assert snapshot(shop) == before


def test_ship_unknown_order_raises_keyerror(shop):
    before = snapshot(shop)
    with pytest.raises(KeyError):
        shop.ship("unknown")
    assert snapshot(shop) == before


def test_cancel_unknown_order_raises_keyerror(shop):
    before = snapshot(shop)
    with pytest.raises(KeyError):
        shop.cancel("unknown")
    assert snapshot(shop) == before


def test_stock_restored_exactly_once(shop):
    shop.cancel("O1")
    shop.place("O2", "A", 5, 100)
    with pytest.raises(ValueError):
        shop.cancel("O1")
    assert shop.stock == {"A": 0}


def test_orders_are_independent(shop):
    shop.place("O2", "A", 1, 100)
    other_order = shop.orders["O2"].copy()
    shop.cancel("O1")
    assert shop.orders["O2"] == other_order
    assert shop.stock == {"A": 4}
