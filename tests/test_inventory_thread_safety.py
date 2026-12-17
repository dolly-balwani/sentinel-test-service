import threading
import pytest
from src.inventory import InventoryService

@pytest.fixture
def inventory():
    svc = InventoryService()
    # start with a known stock level
    svc.stock['item-1'] = 100
    return svc

def test_concurrent_orders_do_not_create_negative_stock(inventory):
    """should fix the original bug"""
    initial_stock = inventory.stock['item-1']
    order_quantity = 1
    # 200 threads each trying to order 1 unit (more than available)
    threads = []
    results = []
    start_barrier = threading.Barrier(parties=200)

    def worker():
        try:
            start_barrier.wait()
        except threading.BrokenBarrierError:
            pass
        success = inventory.process_order('item-1', order_quantity)
        results.append(success)

    for _ in range(200):
        t = threading.Thread(target=worker)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # No stock should be negative
    final_stock = inventory.stock.get('item-1', 0)
    assert final_stock >= 0, "Stock went negative!"
    # The number of successful orders should equal the original stock
    assert sum(results) == initial_stock
    # Final stock should be zero after all successful orders
    assert final_stock == 0

def test_process_order_zero_quantity(inventory):
    """should handle edge case X"""
    # Zero quantity should be a no‑op but succeed (depends on spec; we assume success and no change)
    result = inventory.process_order('item-1', 0)
    assert result is True
    assert inventory.stock['item-1'] == 100

def test_sequential_orders_behave_correctly(inventory):
    """should not regress on Y"""
    # First order reduces stock
    assert inventory.process_order('item-1', 30) is True
    assert inventory.stock['item-1'] == 70
    # Second order reduces further
    assert inventory.process_order('item-1', 70) is True
    assert inventory.stock['item-1'] == 0
    # No more stock left
    assert inventory.process_order('item-1', 1) is False
    assert inventory.stock['item-1'] == 0

def test_order_exceeding_stock_returns_false_and_keeps_stock_intact(inventory):
    """should handle error case Z"""
    # Attempt to order more than available
    result = inventory.process_order('item-1', 200)
    assert result is False
    # Stock should remain unchanged
    assert inventory.stock['item-1'] == 100
    # Also test ordering a non‑existent item
    result_missing = inventory.process_order('nonexistent', 1)
    assert result_missing is False
    assert 'nonexistent' not in inventory.stock
