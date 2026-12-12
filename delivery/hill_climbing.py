"""Improve an assignment with Hill Climbing.

Member 4: Delivery Management and AI.

A solution is {rider_id: [order_id, ...]}. Neighbours are made by moving one
order to another rider, or swapping two orders between riders. Collected
orders never move. The best neighbour is taken while it is strictly better.
The stop order inside each rider is handled by ``planning.best_plan``.
"""

from delivery.orders import COLLECTED
from delivery.planning import best_plan


def evaluate(solution, riders, orders_by_id, now, travel):
    """Total cost of a solution (lower is better)."""
    total = 0.0
    for rider in riders:
        orders = [orders_by_id[i] for i in solution[rider.rider_id]]
        total += best_plan(rider, orders, now, travel)[1]
    return total


def neighbours(solution, riders, orders_by_id):
    """All valid solutions one change away."""
    capacity = {r.rider_id: r.capacity for r in riders}
    movable = [(rider_id, order_id)
               for rider_id, order_ids in solution.items()
               for order_id in order_ids
               if orders_by_id[order_id].status != COLLECTED]

    def copy():
        return {rider_id: list(ids) for rider_id, ids in solution.items()}

    for source, order_id in movable:
        for target in solution:
            if target != source and len(solution[target]) < capacity[target]:
                changed = copy()
                changed[source].remove(order_id)
                changed[target].append(order_id)
                yield changed

    for index, (first_rider, first) in enumerate(movable):
        for second_rider, second in movable[index + 1:]:
            if first_rider != second_rider:
                changed = copy()
                changed[first_rider].remove(first)
                changed[second_rider].remove(second)
                changed[first_rider].append(second)
                changed[second_rider].append(first)
                yield changed


def hill_climb(solution, riders, orders_by_id, now, travel, max_steps=50):
    """Returns (best_solution, starting_cost, final_cost, steps_taken)."""
    current = {rider_id: list(ids) for rider_id, ids in solution.items()}
    cost = start_cost = evaluate(current, riders, orders_by_id, now, travel)
    steps = 0
    while steps < max_steps:
        best, best_cost = None, cost
        for candidate in neighbours(current, riders, orders_by_id):
            value = evaluate(candidate, riders, orders_by_id, now, travel)
            if value < best_cost - 1e-9:
                best, best_cost = candidate, value
        if best is None:
            break
        current, cost = best, best_cost
        steps += 1
    return current, start_cost, cost, steps
