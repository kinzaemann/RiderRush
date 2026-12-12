"""Order assignment as a Constraint Satisfaction Problem.

Member 4: Delivery Management and AI.

Variables    pending orders that fit in the riders' free slots
Domains      riders with at least one free slot
Constraints  a rider holds at most ``capacity`` outstanding orders
             (collected orders are not variables, so they never move)

Solved by backtracking with the Minimum Remaining Values heuristic and
forward checking. Orders that do not fit stay pending.

CSP only finds a *valid* assignment. Hill Climbing improves it afterwards.
"""

from delivery.orders import free_slots


def choose_orders(orders, slots, now):
    """Pick which pending orders to assign when there are not enough slots.

    Orders that can still be on time come first (earliest deadline first),
    then orders that are already late (oldest first).
    """
    ranked = sorted(
        orders,
        key=lambda o: (o.deadline < now, o.deadline, o.order_id))
    return ranked[:slots]


def solve(order_ids, domains, slots):
    """Backtracking search. Returns {order_id: rider_id} or None.

    order_ids  variables to assign
    domains    {order_id: [rider_id, ...]} in preferred order
    slots      {rider_id: free places}
    """
    assignment = {}
    remaining = dict(slots)

    def legal(order_id):
        return [r for r in domains[order_id] if remaining.get(r, 0) > 0]

    def backtrack():
        unassigned = [o for o in order_ids if o not in assignment]
        if not unassigned:
            return True
        # Forward check: all the rest must still fit.
        if len(unassigned) > sum(remaining.values()):
            return False
        order_id = min(unassigned, key=lambda o: len(legal(o)))   # MRV
        # Try the rider with the most room first, to balance the work.
        for rider_id in sorted(legal(order_id),
                               key=lambda r: -remaining[r]):
            assignment[order_id] = rider_id
            remaining[rider_id] -= 1
            if all(legal(o) for o in order_ids if o not in assignment):
                if backtrack():
                    return True
            del assignment[order_id]
            remaining[rider_id] += 1
        return False

    return dict(assignment) if backtrack() else None


def assign_pending(orders, riders, now):
    """CSP assignment of pending orders. Returns {order_id: rider_id}."""
    slots = {r.rider_id: free_slots(r) for r in riders if free_slots(r) > 0}
    chosen = choose_orders(orders, sum(slots.values()), now)
    order_ids = [o.order_id for o in chosen]
    domains = {order_id: list(slots) for order_id in order_ids}
    return solve(order_ids, domains, slots) or {}
