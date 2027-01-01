import sys
import os
import pytest

# Ensure the src directory is on the Python path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.payment import calculate_discount_per_item


def test_calculate_discount_per_item_handles_empty_cart():
    """Bug fix verification: when there are no items the function should return 0.0 instead of raising ZeroDivisionError."""
    total_discount = 50.0
    total_items = 0
    result = calculate_discount_per_item(total_discount, total_items)
    assert result == 0.0


def test_calculate_discount_per_item_normal_case():
    """Typical scenario – the discount is evenly split across items."""
    total_discount = 120.0
    total_items = 4
    result = calculate_discount_per_item(total_discount, total_items)
    assert result == 30.0


def test_calculate_discount_per_item_zero_discount():
    """Regression check: zero discount should yield zero per‑item discount even when items > 0."""
    total_discount = 0.0
    total_items = 7
    result = calculate_discount_per_item(total_discount, total_items)
    assert result == 0.0


def test_calculate_discount_per_item_invalid_input_raises_type_error():
    """Error handling – non‑numeric inputs should raise a TypeError (or propagate the original error)."""
    with pytest.raises(TypeError):
        calculate_discount_per_item("invalid", "data")
