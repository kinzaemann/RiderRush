"""Order and rider information, order generation and order management.

Member 4: Delivery Management.

Nothing here draws on screen or finds routes. Everything works on the shared
``GameState``, ``Order`` and ``Rider`` objects.

Order status:  Pending -> Assigned -> Collected -> Delivered
"""

import random

from config import (
    DIFFICULTY_SETTINGS,
    RANDOM_SEED,
    RIDER_CAPACITY,
    SHIFT_DURATION,
)
from models import Order, Rider

PENDING = "Pending"
ASSIGNED = "Assigned"
COLLECTED = "Collected"
DELIVERED = "Delivered"

PICKUP = "pickup"
DELIVER = "deliver"

FIRST_ORDER_ID = 101


# ---------- Looking things up ----------

def get_order(state, order_id):
    return next((o for o in state.orders if o.order_id == order_id), None)


def get_rider(state, rider_id):
    return next((r for r in state.riders if r.rider_id == rider_id), None)


def pending_orders(state):
    return [o for o in state.orders if o.status == PENDING]


def free_slots(rider):
    return max(0, rider.capacity - len(rider.assigned_orders))


def order_info(state, order_id):
    """Plain dictionary describing one order (for panels and logs)."""
    order = get_order(state, order_id)
    if order is None:
        return None
    nodes = (state.city or {}).get("nodes", {})
    return {
        "order_id": order.order_id,
        "status": order.status,
        "restaurant": nodes.get(order.restaurant, {}).get(
            "name", order.restaurant),
        "customer": nodes.get(order.customer, {}).get("name", order.customer),
        "rider_id": order.assigned_rider,
        "time_left": order.deadline - state.elapsed_time,
    }


def rider_info(state, rider_id):
    """Plain dictionary describing one rider (for panels and logs)."""
    rider = get_rider(state, rider_id)
    if rider is None:
        return None
    return {
        "rider_id": rider.rider_id,
        "status": rider.status,
        "current_node": rider.current_node,
        "orders": list(rider.assigned_orders),
        "free_slots": free_slots(rider),
        "distance_travelled": rider.distance_travelled,
        "stops": list(state.delivery_plans.get(rider_id, [])),
    }


# ---------- Generation ----------

def create_riders(city, difficulty):
    """Create the riders for one difficulty, spread across the city."""
    count = DIFFICULTY_SETTINGS[difficulty]["riders"]
    nodes = city["nodes"]
    junctions = [n for n in sorted(nodes)
                 if nodes[n].get("type") == "Intersection"] or sorted(nodes)
    step = max(1, len(junctions) // count)
    riders = []
    for index in range(count):
        node = junctions[(index * step) % len(junctions)]
        riders.append(Rider(index + 1, node, nodes[node]["position"]))
    return riders


def generate_scenario(city, difficulty, seed=RANDOM_SEED,
                      duration=SHIFT_DURATION):
    """Build every order of a shift in advance.

    The same city, difficulty and seed always give the same orders, so Human
    and AI modes can be compared fairly. Keep the returned list away from the
    AI: it may only see orders that ``release_orders`` has put in the state.
    """
    settings = DIFFICULTY_SETTINGS[difficulty]
    nodes = city["nodes"]
    restaurants = sorted(n for n in nodes if nodes[n]["type"] == "Restaurant")
    customers = sorted(n for n in nodes if nodes[n]["type"] == "Customer")
    if not restaurants or not customers:
        raise ValueError("The city needs restaurants and customers")

    chooser = random.Random(f"{seed}-{difficulty}")
    scenario = []
    arrival = 0
    while arrival < duration:
        scenario.append(Order(
            FIRST_ORDER_ID + len(scenario),
            chooser.choice(restaurants),
            chooser.choice(customers),
            float(arrival),
            float(arrival + settings["delivery_deadline"]),
        ))
        arrival += settings["order_interval"]
    return scenario


def load_scenario(state, scenario):
    """Reset the delivery part of the state for a new shift.

    ``state.order_schedule`` holds only (arrival_time, order_id) pairs, so the
    state never reveals where a future order will be.
    """
    state.orders = []
    state.delivery_plans = {r.rider_id: [] for r in state.riders}
    state.order_schedule = sorted(
        (o.arrival_time, o.order_id) for o in scenario)
    state.next_order_index = 0


def release_orders(state, scenario):
    """Add every order that has arrived by now. Returns the new orders."""
    by_id = {o.order_id: o for o in scenario}
    released = []
    while state.next_order_index < len(state.order_schedule):
        arrival, order_id = state.order_schedule[state.next_order_index]
        if arrival > state.elapsed_time:
            break
        source = by_id[order_id]
        # A fresh copy, so the same scenario can be replayed in the other mode.
        order = Order(source.order_id, source.restaurant, source.customer,
                      source.arrival_time, source.deadline)
        state.orders.append(order)
        released.append(order)
        state.next_order_index += 1
    return released


# ---------- Management ----------

def can_assign(state, order_id, rider_id):
    order = get_order(state, order_id)
    rider = get_rider(state, rider_id)
    return bool(order and rider and order.status == PENDING
                and free_slots(rider) > 0)


def assign_order(state, order_id, rider_id):
    """Give a pending order to a rider (Human mode). Returns True if done."""
    if not can_assign(state, order_id, rider_id):
        return False
    order = get_order(state, order_id)
    rider = get_rider(state, rider_id)
    order.status = ASSIGNED
    order.assigned_rider = rider_id
    rider.assigned_orders.append(order_id)
    state.delivery_plans.setdefault(rider_id, []).extend([
        (order_id, PICKUP, order.restaurant),
        (order_id, DELIVER, order.customer),
    ])
    return True


def change_priority(state, order_id):
    """Do this order first, keeping pickup before delivery."""
    order = get_order(state, order_id)
    if order is None or order.assigned_rider is None:
        return False
    rider = get_rider(state, order.assigned_rider)
    if rider is None or order_id not in rider.assigned_orders:
        return False
    rider.assigned_orders.remove(order_id)
    rider.assigned_orders.insert(0, order_id)
    plan = state.delivery_plans.get(rider.rider_id, [])
    state.delivery_plans[rider.rider_id] = (
        [s for s in plan if s[0] == order_id]
        + [s for s in plan if s[0] != order_id])
    return True


def next_stop(state, rider_id):
    """The (order_id, "pickup"/"deliver", node) a rider should head to."""
    plan = state.delivery_plans.get(rider_id)
    return plan[0] if plan else None


def complete_stop(state, rider_id):
    """Call when a rider reaches a node. Collects or delivers if it is due.

    Returns the completed stop, or None if the rider is not at its next stop.
    """
    rider = get_rider(state, rider_id)
    stop = next_stop(state, rider_id)
    if rider is None or stop is None or rider.current_node != stop[2]:
        return None
    order_id, action, _ = stop
    order = get_order(state, order_id)
    if action == PICKUP:
        order.status = COLLECTED
        order.pickup_time = state.elapsed_time
    else:
        if order.status != COLLECTED:
            return None
        order.status = DELIVERED
        order.delivery_time = state.elapsed_time
        rider.assigned_orders.remove(order_id)
    state.delivery_plans[rider_id].pop(0)
    return stop


def capacity_ok(riders):
    return all(len(r.assigned_orders) <= RIDER_CAPACITY for r in riders)
