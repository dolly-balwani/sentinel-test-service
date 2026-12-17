import threading
import pytest
from src.inventory import InventoryService

@pytest.fixture
def inventory():
    return InventoryService()

def test_process_order_is_thread_safe(inventory):
    """should fix the original bug: concurrent orders should not cause negative stock"""
    item_id = "item-1"
    initial_stock = 100
    inventory.set_stock(item_id, initial_stock)

    # Each thread will try to order 15 units (total demand > stock)
    order_quantity = 15
    thread_count = 10
    results = []

    def worker():
        success = inventory.process_order(item_id, order_quantity)
        results.append(success)

    threads = [threading.Thread(target=worker) for _ in range(thread_count)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # At most floor(initial_stock / order_quantity) orders should succeed
    max_successful = initial_stock // order_quantity
    assert sum(results) == max_successful
    # Stock should never be negative and should reflect the successful orders
    expected_stock = initial_stock - (max_successful * order_quantity)
    assert inventory.stock[item_id] == expected_stock
    assert inventory.stock[item_id] >= 0

def test_process_order_zero_quantity_edge_case(inventory):
    """should handle edge case X: ordering zero quantity should succeed without changing stock"""
    item_id = "item-zero"
    inventory.set_stock(item_id, 10)
    assert inventory.process_order(item_id, 0) is True
    # Stock should remain unchanged
    assert inventory.stock[item_id] == 10

def test_process_order_insufficient_stock_regression(inventory):
    """should not regress on Y: ordering more than available stock should fail and leave stock unchanged"""
    item_id = "item-insufficient"
    inventory.set_stock(item_id, 5)
    assert inventory.process_order(item_id, 10) is False
    # Stock should stay the same
    assert inventory.stock[item_id] == 5

def test_process_order_unknown_item_error_case(inventory):
    """should handle error case Z: processing order for unknown item should return False and not create entry"""
    unknown_item = "nonexistent"
    # No stock set for this item
    assert inventory.process_order(unknown_item, 1) is False
    # Ensure the stock dict does not contain the unknown item after the call
    assert unknown_item not in inventory.stock
