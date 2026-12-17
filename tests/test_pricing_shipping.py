"""Shipping rules (requirements R-P1, R-P4)."""
import pytest

from bookstore.pricing import shipping_fee


@pytest.mark.parametrize("premium", [True, False])
@pytest.mark.parametrize("express", [True, False])
def test_shipping_negative_subtotal_raises(premium, express):
    with pytest.raises(ValueError):
        shipping_fee(-1, premium, express)


def test_shipping_zero_subtotal_is_valid():
    assert shipping_fee(0, False, False) == 1000


@pytest.mark.parametrize("premium", [True, False])
@pytest.mark.parametrize("express", [True, False])
@pytest.mark.parametrize("subtotal", [15000, 15001, 100000])
def test_free_shipping_at_threshold(subtotal, premium, express):
    assert shipping_fee(subtotal, premium, express) == 0


@pytest.mark.parametrize("express", [True, False])
@pytest.mark.parametrize("subtotal", [0, 1, 14999])
def test_premium_shipping_below_threshold(subtotal, express):
    assert shipping_fee(subtotal, True, express) == 500


@pytest.mark.parametrize("subtotal", [0, 1, 14999])
def test_non_premium_express_shipping(subtotal):
    assert shipping_fee(subtotal, False, True) == 1500


@pytest.mark.parametrize("subtotal", [0, 1, 14999])
def test_standard_shipping_below_threshold(subtotal):
    assert shipping_fee(subtotal, False, False) == 1000


# Full decision table: threshold x premium x express
@pytest.mark.parametrize(
    "subtotal, premium, express, expected",
    [
        (15000, True, True, 0),
        (15000, True, False, 0),
        (15000, False, True, 0),
        (15000, False, False, 0),
        (14999, True, True, 500),
        (14999, True, False, 500),
        (14999, False, True, 1500),
        (14999, False, False, 1000),
    ],
)
def test_shipping_full_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected
