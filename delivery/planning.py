"""Delivery planning: in what order should a rider visit its stops?

Member 4: Delivery Management.

Routes come from the Navigation module through a ``travel`` function:

    travel(start_node, goal_node) -> (travel_time, distance)

Use ``make_travel`` to build it from Navigation's ``find_route``.
"""

from config import (
    DISTANCE_PENALTY,
    LATE_SCORE,
    ON_TIME_SCORE,
    SHIFT_DURATION,
    UNDELIVERED_PENALTY,
)
from delivery.orders import COLLECTED, DELIVER, PICKUP

# Small weight so that, at equal score, faster deliveries are preferred.
TIME_WEIGHT = 0.01


def make_travel(city, find_route, algorithm="A*"):
    """Wrap ``find_route(city, start, goal, algorithm)`` with a cache.

    Make a new one for every planning step, because traffic changes.
    """
    cache = {}

    def travel(start, goal):
        if start == goal:
            return 0.0, 0.0
        if (start, goal) not in cache:
            route = find_route(city, start, goal, algorithm)
            cache[(start, goal)] = (
                (route["travel_time"], route["distance"])
                if route["found"] else (float("inf"), float("inf")))
        return cache[(start, goal)]

    return travel


def start_of(rider):
    """Where a new route can begin.

    A rider half way along a road has to finish that road first.
    """
    path = rider.current_path
    if rider.edge_progress > 0 and rider.path_index + 1 < len(path):
        return path[rider.path_index + 1]
    return rider.current_node


def stops_for(order):
    """The stops still needed for one order."""
    stops = []
    if order.status != COLLECTED:
        stops.append((order.order_id, PICKUP, order.restaurant))
    stops.append((order.order_id, DELIVER, order.customer))
    return stops


def is_valid_plan(stops, orders_by_id):
    """Every order appears correctly: pickup (if needed) before delivery."""
    seen = {}
    for order_id, action, _ in stops:
        seen.setdefault(order_id, []).append(action)
    for order_id, actions in seen.items():
        collected = orders_by_id[order_id].status == COLLECTED
        if actions != ([DELIVER] if collected else [PICKUP, DELIVER]):
            return False
    return True


def plan_cost(stops, start_node, now, orders_by_id, travel):
    """Lower is better: the negative of the score this plan should earn.

    A delivery that would arrive after the shift ends earns nothing and counts
    as undelivered.
    """
    node = start_node
    clock = now
    cost = 0.0
    for order_id, action, goal in stops:
        travel_time, distance = travel(node, goal)
        if travel_time == float("inf"):
            return float("inf")
        clock += travel_time
        cost += distance * DISTANCE_PENALTY
        node = goal
        if action == DELIVER:
            if clock > SHIFT_DURATION:
                cost += UNDELIVERED_PENALTY
            elif clock <= orders_by_id[order_id].deadline:
                cost -= ON_TIME_SCORE
            else:
                cost -= LATE_SCORE
            cost += TIME_WEIGHT * (clock - now)
    return cost


def interleavings(stops):
    """Every ordering of the stops that keeps each order's own sequence."""
    queues = {}
    for stop in stops:
        queues.setdefault(stop[0], []).append(stop)

    def build(done):
        if len(done) == len(stops):
            yield list(done)
            return
        for order_id, queue in queues.items():
            used = sum(1 for s in done if s[0] == order_id)
            if used < len(queue):
                done.append(queue[used])
                yield from build(done)
                done.pop()

    yield from build([])


def best_plan(rider, orders, now, travel):
    """Cheapest stop order for one rider carrying ``orders``.

    A rider holds at most two orders, so checking every ordering is cheap.
    """
    orders_by_id = {o.order_id: o for o in orders}
    stops = [s for order in orders for s in stops_for(order)]
    if not stops:
        return [], 0.0
    start = start_of(rider)
    best, best_cost = None, float("inf")
    for candidate in interleavings(stops):
        cost = plan_cost(candidate, start, now, orders_by_id, travel)
        if best is None or cost < best_cost:
            best, best_cost = candidate, cost
    return best, best_cost
