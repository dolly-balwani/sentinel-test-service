import threading
import pytest
from src.inventory import InventoryService

@pytest.fixture
def inventory():
    return InventoryService()


def test_concurrent_orders_no_negative_stock(inventory):
    """should fix the original bug

    Simulate many concurrent orders that together exceed the available stock.
    The lock should prevent the stock from going negative and only allow
    as many orders as the stock permits.
    """
    item_id = "item1"
    initial_stock = 100
    order_quantity = 15
    inventory.stock[item_id] = initial_stock

    success_counter = 0
    success_counter_lock = threading.Lock()

    def attempt_order():
        nonlocal success_counter
        if inventory.process_order(item_id, order_quantity):
            with success_counter_lock:
                success_counter += 1

    threads = [threading.Thread(target=attempt_order) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # At most floor(initial_stock / order_quantity) orders should have succeeded
    max_possible = initial_stock // order_quantity
    assert success_counter == max_possible
    # Stock should never be negative
    assert inventory.stock[item_id] >= 0
    # Remaining stock should equal initial minus the quantity of successful orders
    expected_remaining = initial_stock - (success_counter * order_quantity)
    assert inventory.stock[item_id] == expected_remaining


def test_edge_case_zero_quantity(inventory):
    """should handle edge case X

    Ordering a quantity of zero should be a no‑op that returns True and does not
    modify the stock level.
    """
    item_id = "item2"
    inventory.stock[item_id] = 10
    result = inventory.process_order(item_id, 0)
    assert result is True
    assert inventory.stock[item_id] == 10


def test_insufficient_stock_handling(inventory):
    """should not regress on Y

    When the requested quantity exceeds the available stock, the method must
    return False and leave the stock unchanged.
    """
    item_id = "item3"
    inventory.stock[item_id] = 5
    result = inventory.process_order(item_id, 10)
    assert result is False
    assert inventory.stock[item_id] == 5


def test_negative_quantity_error_case(inventory):
    """should handle error case Z

    Supplying a negative quantity should be treated as invalid – the method
    must return False and must not alter the stock level.
    """
    item_id = "item4"
    inventory.stock[item_id] = 20
    result = inventory.process_order(item_id, -3)
    assert result is False
    assert inventory.stock[item_id] == 20
