"""Discount rules (requirements R-P1, R-P2, R-P3)."""
import pytest

from bookstore.pricing import discount_rate


# R-P1: negative subtotal is rejected, zero is valid
@pytest.mark.parametrize("premium", [True, False])
@pytest.mark.parametrize("coupon", [True, False])
def test_discount_negative_subtotal_raises(premium, coupon):
    with pytest.raises(ValueError):
        discount_rate(-1, premium, coupon)


def test_discount_zero_subtotal_is_valid():
    assert discount_rate(0, False, False) == 0


# R-P2: premium 15% at >= 10000, otherwise 10%
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        (0, 10),
        (1, 10),
        (9999, 10),
        (10000, 15),
        (10001, 15),
        (50000, 15),
    ],
)
def test_premium_discount_boundary(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


@pytest.mark.parametrize("subtotal", [5000, 10000, 20000])
def test_premium_with_coupon_does_not_stack(subtotal):
    assert discount_rate(subtotal, True, True) == discount_rate(subtotal, True, False)


# R-P3: non-premium gets 5% with coupon, otherwise nothing
@pytest.mark.parametrize("subtotal", [0, 1, 9999, 10000, 15000, 100000])
def test_non_premium_coupon_gives_five_percent(subtotal):
    assert discount_rate(subtotal, False, True) == 5


@pytest.mark.parametrize("subtotal", [0, 1, 9999, 10000, 15000, 100000])
def test_non_premium_without_coupon_gets_nothing(subtotal):
    assert discount_rate(subtotal, False, False) == 0


# Full decision table (reduced form has 4 rules, see docs/test_design.md)
@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected",
    [
        (10000, True, True, 15),
        (10000, True, False, 15),
        (9999, True, True, 10),
        (9999, True, False, 10),
        (10000, False, True, 5),
        (9999, False, True, 5),
        (10000, False, False, 0),
        (9999, False, False, 0),
    ],
)
def test_discount_full_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected
