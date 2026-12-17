import pytest

from src.payment import calculate_discount_per_item


def test_calculate_discount_per_item_no_items():
    """should fix the original bug
    Ensure that an empty cart (total_items == 0) returns 0.0 and does not raise ZeroDivisionError.
    """
    assert calculate_discount_per_item(total_discount=10.0, total_items=0) == 0.0


def test_calculate_discount_per_item_normal():
    """should not regress on Y
    Verify normal behaviour when total_items > 0.
    """
    assert calculate_discount_per_item(total_discount=10.0, total_items=5) == 2.0


def test_calculate_discount_per_item_zero_discount():
    """should handle edge case X
    When the total discount is zero, the result should be 0.0 regardless of item count.
    """
    assert calculate_discount_per_item(total_discount=0.0, total_items=5) == 0.0


def test_calculate_discount_per_item_negative_values():
    """should handle error case Z
    Check that negative discount values are processed correctly (no exception, proper arithmetic).
    """
    assert calculate_discount_per_item(total_discount=-5.0, total_items=5) == -1.0
