import threading
import pytest
from src.inventory import InventoryService


@pytest.fixture
def inventory():
    svc = InventoryService()
    svc.stock = {"item1": 10}
    return svc


def test_fix_original_bug_concurrent_orders(inventory):
    """should fix the original bug"""
    results = []
    def worker():
        # each thread tries to order 3 units of item1
        success = inventory.process_order("item1", 3)
        results.append(success)

    threads = [threading.Thread(target=worker) for _ in range(5)]  # 5 * 3 = 15 > stock
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # At most floor(10/3) = 3 orders should succeed
    assert sum(results) == 3
    # Stock should never become negative and reflect remaining units
    assert inventory.stock["item1"] == 10 - 3 * 3
    assert inventory.stock["item1"] >= 0


def test_handle_edge_case_zero_quantity(inventory):
    """should handle edge case X"""
    # Ordering zero should succeed and leave stock unchanged
    assert inventory.process_order("item1", 0) is True
    assert inventory.stock["item1"] == 10


def test_not_regress_on_insufficient_stock(inventory):
    """should not regress on Y"""
    # Request more than available should fail and not modify stock
    assert inventory.process_order("item1", 20) is False
    assert inventory.stock["item1"] == 10


def test_handle_error_case_nonexistent_item(inventory):
    """should handle error case Z"""
    # Item not present in stock defaults to 0, any positive quantity fails
    assert inventory.process_order("unknown_item", 1) is False
    # Stock dict should not create a new entry for unknown_item
    assert "unknown_item" not in inventory.stock
