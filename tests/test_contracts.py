from models import Order, Rider
from game.game_state import GameState


state = GameState()

# Create sample orders
order1 = Order(101, "N01", "N15", 0, 60)
order2 = Order(102, "N03", "N18", 10, 70)

# Create sample rider
rider1 = Rider(1, "N05", (200, 150))

# Store shared objects
state.orders = [order1, order2]
state.riders = [rider1]

# Sample delivery plan
state.delivery_plans = {
    1: [
        (101, "pickup", "N01"),
        (101, "deliver", "N15")
    ]
}

# Test delivery plan format
assert state.delivery_plans[1][0] == (
    101, "pickup", "N01"
)

print("Delivery plan format: PASSED")

# Test scenario information
state.order_schedule = [
    (0, 101),
    (10, 102)
]

assert len(state.order_schedule) == 2
assert state.next_order_index == 0

print("Scenario storage: PASSED")

# Test route comparison storage
state.route_comparison = {
    "BFS": {},
    "DFS": {},
    "A*": {}
}

assert "A*" in state.route_comparison

print("Route comparison storage: PASSED")

# Verify independent GameState objects
state2 = GameState()

assert state2.orders == []
assert state2.delivery_plans == {}
assert state2.order_schedule == []

print("Independent game states: PASSED")

print("\nAll contract storage tests passed!")