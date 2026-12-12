"""The AI dispatcher: CSP assignment, Hill Climbing, then delivery plans.

Member 4: Delivery Management and AI.

It only looks at orders already in the state and at current travel times, so
it cannot see future orders or future traffic.
"""

from delivery.csp import assign_pending
from delivery.hill_climbing import hill_climb
from delivery.orders import ASSIGNED, PENDING, get_order, pending_orders
from delivery.planning import best_plan


def plan_ai(state, travel):
    """Assign pending orders and (re)build every rider's delivery plan.

    Call it when new orders arrive, when a rider frees a slot, or when
    traffic changes. Returns {order_id: rider_id} for newly assigned orders.
    """
    riders = state.riders
    new = assign_pending(pending_orders(state), riders, state.elapsed_time)
    orders_by_id = {o.order_id: o for o in state.orders}

    solution = {r.rider_id: list(r.assigned_orders) for r in riders}
    for order_id, rider_id in new.items():
        solution[rider_id].append(order_id)

    if state.hill_climbing_enabled:
        solution, before, after, steps = hill_climb(
            solution, riders, orders_by_id, state.elapsed_time, travel)
        if steps:
            state.ai_logs.append(
                f"Hill Climbing: {steps} change(s), expected score "
                f"+{before - after:.0f}")

    assigned = {}
    for rider in riders:
        order_ids = solution[rider.rider_id]
        plan, _ = best_plan(rider, [orders_by_id[i] for i in order_ids],
                            state.elapsed_time, travel)
        state.delivery_plans[rider.rider_id] = plan
        # Keep the rider's list in the order the deliveries will be made.
        rider.assigned_orders = [s[0] for s in plan if s[1] == "deliver"]
        for order_id in order_ids:
            order = get_order(state, order_id)
            if order.status == PENDING:
                order.status = ASSIGNED
                assigned[order_id] = rider.rider_id
                state.ai_logs.append(
                    f"CSP: order #{order_id} -> Rider {rider.rider_id}")
            elif order.assigned_rider != rider.rider_id:
                state.ai_logs.append(
                    f"Order #{order_id} moved to Rider {rider.rider_id}")
            order.assigned_rider = rider.rider_id
    return assigned
