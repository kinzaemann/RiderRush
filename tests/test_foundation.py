from models import Order, Rider
from game.game_state import GameState
from config import RIDER_CAPACITY, SHIFT_DURATION


# Create test objects
order = Order(101, "N01", "N15", 10.0, 70.0)

rider = Rider(1, "N05", (200, 150))

state = GameState()


# Test the Order class
assert order.order_id == 101
assert order.status == "Pending"
assert order.deadline == 70.0
assert order.assigned_rider is None

print("Order class: PASSED")


# Test the Rider class
assert rider.rider_id == 1
assert rider.capacity == RIDER_CAPACITY
assert rider.assigned_orders == []
assert rider.status == "Idle"

print("Rider class: PASSED")


# Test the GameState class
assert state.screen == "home"
assert state.score == 0
assert state.time_left == SHIFT_DURATION
assert state.paused == False

print("GameState class: PASSED")


# Test shared information
state.orders.append(order)
state.riders.append(rider)

assert len(state.orders) == 1
assert len(state.riders) == 1

print("Shared information: PASSED")


# Test separate rider lists
rider2 = Rider(2, "N06", (300, 150))

rider.assigned_orders.append(101)

assert rider2.assigned_orders == []

print("Independent rider data: PASSED")

print("\nAll foundation tests passed successfully!")
