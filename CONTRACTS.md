# Rider Rush — Shared Integration Contracts

These contracts supplement the Rider Rush Team Specification PDF. All members must follow the same shared models, function signatures and data formats.

## 1. General Rules

- Use Order and Rider from models.py.
- Use GameState from game/game_state.py.
- Use common settings from config.py.
- Do not create duplicate shared classes.
- Do not change shared interfaces without team agreement.
- Use seconds for all game timing.
- Use simulated road-distance units for distance.
- Use exact capitalization for all shared statuses.

## 2. City Format

city is a dictionary containing:

- city["nodes"]: Dictionary of node IDs and node information.
- city["graph"]: Dictionary containing road connections.

Each node contains position, type and name.

Allowed node types:

- Restaurant
- Customer
- Intersection

Each road contains distance, base_time and travel_time.

Road connections must be consistent in both directions for two-way roads.

## 3. Navigation Functions — Member 3

**load_city()**

Returns a fresh city dictionary containing nodes and graph.

**bfs(graph, start, goal)**

**dfs(graph, start, goal)**

**astar(graph, start, goal, nodes)**

**find_route(city, start, goal, algorithm)**

All search functions return a dictionary containing:

- found: Boolean.
- path: List of node IDs.
- nodes_explored: Integer.
- distance: Number or None.
- travel_time: Number or None.

When no route exists, found is False and path is an empty list.

When start and goal are identical, return a successful route containing that node, with zero distance and travel time.

**draw_city(surface, city, riders)**

Draws the city and riders on the supplied map surface.

**update_movement(rider, city, dt)**

Updates the rider's movement attributes and actual distance travelled.

Proposed return dictionary:

- arrived: True when the destination is reached.
- node: Destination node ID when arrived, otherwise None.
- reached_node: True when an intersection or destination is reached.

Arrival must not be repeatedly reported for an idle rider.

Route recalculation should occur at the next reached node rather than teleporting or reversing a rider midway through a road.

**update_traffic(city, elapsed_time)**

Updates current road travel times using the agreed scenario events.

The source of the traffic schedule must be agreed with the integration member.

## 4. Delivery Management Functions — Member 4

**generate_order(city, elapsed_time, settings)**

Returns an Order object.

Uses valid city node IDs.

Order IDs and random generation must support reproducible scenarios controlled by the integration member.

**assign_order(order, rider)**

Validates and applies a pending order assignment.

Returns True on success and False on failure.

Updates both order.assigned_rider and rider.assigned_orders when successful.

**csp_assign(orders, riders)**

Returns a dictionary mapping pending order IDs to rider IDs or None.

Uses actual backtracking and prioritizes assigning the maximum feasible number of pending orders.

Does not modify live objects while searching.

**build_delivery_plan(orders, riders, assignments)**

Returns a dictionary mapping rider IDs to lists of upcoming stops.

Each stop is a tuple containing:

(order_id, action, node_id)

Allowed actions are "pickup" and "deliver".

Existing collected orders must be included as delivery stops without additional pickup stops.

**hill_climbing(plan, state, route_cost)**

Returns a dictionary containing:

- plan
- initial_cost
- final_cost
- iterations
- improved

The route_cost callback accepts start, goal and algorithm, and returns the standard navigation result dictionary.

Hill Climbing must not modify live game objects while evaluating alternative plans.

It must preserve capacity, pickup-before-delivery and collected-order ownership constraints.

It must account for the rider's committed movement when estimating alternative plans.

**apply_delivery_plan(state, plan)**

Validates and applies a complete delivery plan.

Synchronizes order assignments, rider assignment lists and state.delivery_plans.

Returns True when applied successfully and False if the plan is invalid.

Must not interrupt an active road segment.

**process_arrival(state, rider, node_id)**

Processes the next planned pickup or delivery after a confirmed arrival.

Uses state.elapsed_time for pickup and delivery timestamps.

Returns True when a planned stop is completed and False otherwise.

Removes a completed stop from the plan.

A delivered order must release its rider's capacity.

## 5. Shared Order Statuses

- Pending
- Assigned
- Collected
- Delivered

Late orders remain Delivered after successful delivery.

## 6. Shared Rider Statuses

- Idle
- Picking Up
- Delivering

Capacity is determined from assigned_orders.

assigned_orders contains outstanding order IDs, not Order objects.

## 7. GUI Functions — Member 2

- draw_home_screen(surface, state)
- draw_setup_screen(surface, state)
- draw_game_screen(surface, state)
- draw_results_screen(surface, state)
- handle_event(event, state)

Drawing functions display information without executing delivery algorithms.

handle_event returns an action dictionary or None.

Examples:

{"action": "select_order", "order_id": 101}

{"action": "select_rider", "rider_id": 2}

{"action": "assign_order"}

{"action": "select_astar"}

Use all other button action names from the Team Specification PDF.

## 8. Integration Functions — Member 1

- start_shift(state)
- update_game(state, dt)
- handle_action(state, action)
- calculate_score(state)
- calculate_metrics(state)
- finish_shift(state)

The integration member controls game timing, scenario schedules, game modes, scoring, screen transitions and performance comparisons.

Only the integration controller should advance the game clock.

## 9. Fair Comparison

Human and AI comparisons must use identical:

- City and starting road conditions.
- Difficulty settings.
- Starting rider positions.
- Order arrival schedules.
- Traffic event schedules.
- Navigation strategy.
- Shift duration.
- Scoring rules.

Each replay starts with fresh game objects.

The AI must not use future order or traffic information.

## 10. Scoring Rules

- On-time delivery: +100.
- Late delivery: +30.
- Undelivered order at the end: −50.
- Actual distance travelled: −0.1 per distance unit.

Each generated order must be counted exactly once in the final delivery outcome categories.

## 11. Ownership

Member 1: main.py, config.py, game/

Member 2: ui/, interface assets

Member 3: navigation/, data/city.json, map assets

Member 4: delivery/

Shared files: models.py, requirements.txt, CONTRACTS.md

Any changes to shared interfaces must be communicated before implementation.