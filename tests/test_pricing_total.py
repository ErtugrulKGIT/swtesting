"""Order total (requirements R-P1, R-P5)."""
import pytest

from bookstore.pricing import order_total


def test_total_negative_subtotal_raises():
    with pytest.raises(ValueError):
        order_total(-1, False, False, False)


def test_total_zero_subtotal_is_just_shipping():
    assert order_total(0, False, False, False) == 1000


@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected",
    [
        # no discount, standard / express shipping
        (5000, False, False, False, 5000 + 1000),
        (5000, False, False, True, 5000 + 1500),
        # coupon: 5% off
        (5000, False, True, False, 5000 - 250 + 1000),
        # premium below / at the 10000 boundary
        (9999, True, False, False, 9999 - 999 + 500),
        (10000, True, False, False, 10000 - 1500 + 500),
        # free shipping is decided on the original subtotal
        (15000, False, False, False, 15000),
        (15000, True, False, False, 15000 - 2250),
        (14999, False, False, False, 14999 + 1000),
    ],
)
def test_order_total_examples(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected


@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected_total",
    [
        (999, True, False, 999 - 99 + 500),      # 99.9 -> 99
        (19, False, True, 19 - 0 + 1000),        # 0.95 -> 0
        (101, False, True, 101 - 5 + 1000),      # 5.05 -> 5
        (10001, True, False, 10001 - 1500 + 500),  # 1500.15 -> 1500
    ],
)
def test_discount_is_rounded_down(subtotal, premium, coupon, expected_total):
    assert order_total(subtotal, premium, coupon, False) == expected_total


def test_shipping_eligibility_uses_original_subtotal():
    # 15000 with 15% off drops below the free-shipping line, yet ships free
    assert order_total(15000, True, False, False) == 12750
