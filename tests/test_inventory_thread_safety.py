import threading
import pytest
from src.inventory import InventoryService

@pytest.fixture
def inventory():
    svc = InventoryService()
    return svc

def test_fix_original_bug(inventory):
    """should fix the original bug"""
    item_id = "widget"
    inventory.stock[item_id] = 10
    # Each thread tries to order 3 units (total demand 15 > stock)
    success_counter = 0
    lock = threading.Lock()

    def worker():
        nonlocal success_counter
        if inventory.process_order(item_id, 3):
            with lock:
                success_counter += 1

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # At most floor(10/3) = 3 orders should succeed
    assert success_counter == 3
    # Stock must never be negative
    assert inventory.stock[item_id] >= 0
    # Remaining stock should be 10 - 3*3 = 1
    assert inventory.stock[item_id] == 1

def test_handle_edge_case_zero_quantity(inventory):
    """should handle edge case X"""
    item_id = "gadget"
    inventory.stock[item_id] = 5
    # Ordering zero should be a no‑op but succeed
    result = inventory.process_order(item_id, 0)
    assert result is True
    # Stock must remain unchanged
    assert inventory.stock[item_id] == 5

def test_no_regression_unknown_item(inventory):
    """should not regress on Y"""
    # Item does not exist in stock
    item_id = "nonexistent"
    result = inventory.process_order(item_id, 1)
    # Should return False and not create the key
    assert result is False
    assert item_id not in inventory.stock

def test_handle_error_negative_quantity(inventory):
    """should handle error case Z"""
    item_id = "widget"
    inventory.stock[item_id] = 5
    # Negative quantity is nonsensical; the method should reject it
    result = inventory.process_order(item_id, -2)
    # Expect False and stock unchanged
    assert result is False
    assert inventory.stock[item_id] == 5
