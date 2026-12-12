# Delivery Management and AI (Member 4)

| File | What it does |
|---|---|
| `orders.py` | Order and rider information, scenario generation, assigning, collecting, delivering |
| `planning.py` | Best stop order for one rider |
| `csp.py` | CSP order assignment (backtracking, MRV, forward checking) |
| `hill_climbing.py` | Moves and swaps uncollected orders to raise the expected score |
| `ai_planner.py` | `plan_ai`: CSP, then Hill Climbing, then delivery plans |

This package does not draw, move riders or find routes.

## How to connect it

Set up a shift:

```python
from delivery import orders

state.city = create_city()                       # Navigation
state.riders = orders.create_riders(state.city, state.difficulty)
scenario = orders.generate_scenario(state.city, state.difficulty)
orders.load_scenario(state, scenario)
```

Keep `scenario` in the game controller, not in `state`, so the AI cannot see
future orders. Reuse the same seed for Human and AI modes.

Every game tick:

```python
from delivery.ai_planner import plan_ai
from delivery.planning import make_travel

new_orders = orders.release_orders(state, scenario)
if state.mode == "AI" and (new_orders or slot_freed or traffic_changed):
    plan_ai(state, make_travel(state.city, find_route, "A*"))

for rider in state.riders:
    stop = orders.next_stop(state, rider.rider_id)   # where to move to
    # ... Navigation moves the rider towards stop[2] ...
    orders.complete_stop(state, rider.rider_id)      # collects or delivers
```

Human mode uses `orders.assign_order(state, order_id, rider_id)` and
`orders.change_priority(state, order_id)`.

`plan_ai` may change a rider's next stop, so compare `next_stop(...)[2]` with
`rider.target_node` and reroute when they differ.

## Tests

```
python -m unittest tests.test_delivery -v
```
