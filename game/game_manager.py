from config import SHIFT_DURATION, RANDOM_SEED

from navigation.city_map import create_city
from navigation.route_finder import find_route
from navigation.traffic import update_traffic, TRAFFIC_INTERVAL
from navigation.movement import update_movement

from delivery.orders import (
    create_riders, generate_scenario, load_scenario,
    release_orders, change_priority, next_stop,
    complete_stop, get_order, get_rider
)

from delivery.planning import make_travel
from delivery.ai_planner import plan_ai

from game.scoring import calculate_score
from game.metrics import calculate_metrics
from game.human_mode import human_assign_order


def start_shift(state):

    state.city = create_city()
    state.riders = create_riders(state.city, state.difficulty)

    state.elapsed_time = 0.0
    state.time_left = float(SHIFT_DURATION)
    state.score = 0
    state.paused = False

    state.selected_order_id = None
    state.selected_rider_id = None
    state.route_result = None
    state.route_comparison = {}
    state.ai_logs = []
    state.results = {}
    state.message = ""

    state._scenario = generate_scenario(
        state.city, state.difficulty, RANDOM_SEED
    )

    load_scenario(state, state._scenario)
    update_traffic(state.city, 0, state.difficulty)
    release_orders(state, state._scenario)

    if state.mode == "AI":
        state.algorithm = "A*"
        dispatch_ai(state)

    state.screen = "game"


def dispatch_ai(state):

    travel = make_travel(state.city, find_route, "A*")
    plan_ai(state, travel)


def update_game(state, dt):

    if state.screen != "game" or state.paused:
        return

    if state.time_left <= 0 or dt <= 0:
        return

    dt = min(dt, state.time_left)
    previous_period = int(state.elapsed_time // TRAFFIC_INTERVAL)
    state.elapsed_time += dt
    state.time_left = max(
        0.0, state.time_left - dt
    )

    update_traffic(state.city, state.elapsed_time, state.difficulty)

    new_orders = release_orders(state, state._scenario)

    current_period = int(state.elapsed_time // TRAFFIC_INTERVAL)

    traffic_changed = current_period != previous_period

    if state.mode == "AI":

        if traffic_changed:
            state.ai_logs.append("Traffic changed: AI replanning")

        if new_orders or traffic_changed:
            dispatch_ai(state)
    move_riders(state, dt)
    calculate_score(state)

    if state.time_left <= 0:
        finish_shift(state)


def move_riders(state, dt):

    for rider in state.riders:

        stop = next_stop(state, rider.rider_id)

        if stop is None:

            if rider.edge_progress > 0:
                rider.current_path = rider.current_path[
                    :rider.path_index + 2
                ]
                update_movement(rider, state.city, dt)
            else:
                rider.current_path = []
                rider.path_index = 0
                rider.target_node = None
                rider.status = "Idle"

            rider.available = (
                len(rider.assigned_orders) < rider.capacity
            )
            continue

        order_id, action, destination = stop

        order = get_order(state, order_id)

        if state.mode == "AI":
            algorithm = "A*"
        else:
            algorithm = order.algorithm
        if (
            rider.edge_progress > 0
            and rider.current_path
            and (
                rider.current_path[-1] != destination
                or rider.algorithm != algorithm
            )
        ):
            rider.current_path = rider.current_path[
                :rider.path_index + 2
            ]
            update_movement(rider, state.city, dt)

            rider.available = (
                len(rider.assigned_orders) < rider.capacity
            )
            continue

        if rider.edge_progress == 0:

            if rider.current_node == destination:
                completed = complete_stop(state, rider.rider_id)
                rider.current_path = []
                rider.path_index = 0
                rider.target_node = None

                rider.available = (
                    len(rider.assigned_orders) < rider.capacity
                )
                if completed is not None:
                    rider.status = "Idle"
                    if state.mode == "AI" and completed[1] == "deliver":
                        dispatch_ai(state)
                continue

            route_is_current = (
                rider.current_path
                and rider.current_path[-1] == destination
                and rider.algorithm == algorithm
                and rider.path_index < len(rider.current_path) - 1
            )

            if not route_is_current:
                result = find_route(
                    state.city,
                    rider.current_node,
                    destination,
                    algorithm
                )

                if not result["found"]:
                    continue

                rider.current_path = result["path"]
                rider.path_index = 0
                rider.algorithm = algorithm

        update_movement(rider, state.city, dt)

        if (rider.current_node == destination
                and rider.edge_progress == 0):

            completed = complete_stop(state, rider.rider_id)
            rider.current_path = []
            rider.path_index = 0
            rider.target_node = None

            if state.mode == "AI" and completed is not None:
                if completed[1] == "deliver":
                    dispatch_ai(state)

        rider.available = (
            len(rider.assigned_orders) < rider.capacity
        )

        stop = next_stop(state, rider.rider_id)

        if stop is None:
            rider.status = "Idle"
        elif stop[1] == "pickup":
            rider.status = "Picking Up"
        else:
            rider.status = "Delivering"


def finish_shift(state):

    completed_shift = state.elapsed_time >= SHIFT_DURATION - 0.001

    state.time_left = 0.0
    calculate_score(state)

    state.results = calculate_metrics(state)

    # Only compare results from the same difficulty
    if state.metrics_difficulty != state.difficulty:
        state.metrics = {}

    state.metrics_difficulty = state.difficulty

    # Only completed shifts qualify for comparison
    if completed_shift:
        state.metrics[state.mode] = state.results.copy()
    else:
        state.metrics.pop(state.mode, None)
        state.message = "Incomplete shift: not eligible for comparison."

    state.screen = "results"


def handle_action(state, action):

    if not action:
        return

    name = action.get("action")

    if name == "select_human":
        state.mode = "Human"
        state.screen = "setup"

    elif name == "select_ai":
        state.mode = "AI"
        state.screen = "setup"

    elif name == "select_easy":
        state.difficulty = "Easy"

    elif name == "select_medium":
        state.difficulty = "Medium"

    elif name == "select_hard":
        state.difficulty = "Hard"

    elif name == "toggle_hill_climbing":
        state.hill_climbing_enabled = not state.hill_climbing_enabled

    elif name == "start_game":
        if state.screen == "home":
            state.screen = "setup"
        else:
            start_shift(state)

    elif name == "restart_game":
        if action.get("mode") in ("Human", "AI"):
            state.mode = action["mode"]
        start_shift(state)

    elif name == "show_help":
        state.screen = "help"

    elif name == "go_home":
        state.screen = "home"

    elif name == "pause_game":
        state.paused = True

    elif name == "resume_game":
        state.paused = False

    elif name == "end_shift":
        finish_shift(state)

    elif name == "select_order":
        state.selected_order_id = action.get("order_id")
        state.route_result = None
        state.route_comparison = {}

    elif name == "select_rider":
        state.selected_rider_id = action.get("rider_id")
        state.route_result = None
        state.route_comparison = {}

    elif name == "compare_routes":
        compare_routes(state)
        state.paused = True

    elif name == "close_comparison":
        state.route_result = None
        state.route_comparison = {}
        state.paused = False

    elif state.mode == "Human":

        if name == "select_bfs":
            state.algorithm = "BFS"

        elif name == "select_dfs":
            state.algorithm = "DFS"

        elif name == "select_astar":
            state.algorithm = "A*"

        elif name == "assign_order" and not state.paused:
            human_assign_order(
                state,
                action.get("order_id", state.selected_order_id),
                action.get("rider_id", state.selected_rider_id)
            )

        elif name == "change_priority" and not state.paused:
            change_priority(
                state,
                action.get("order_id", state.selected_order_id)
            )


def compare_routes(state):
    state.route_result = None
    state.route_comparison = {}
    order = get_order(state, state.selected_order_id)
    rider = get_rider(state, state.selected_rider_id)

    if order is None or rider is None:
        state.message = "Select an order and a rider first!"
        return

    if order.status == "Delivered":
        state.message = "This order has already been delivered!"
        return

    if order.status == "Collected":
        destination = order.customer
    else:
        destination = order.restaurant

    results = {}

    for algorithm in ("BFS", "DFS", "A*"):

        results[algorithm] = find_route(
            state.city,
            rider.current_node,
            destination,
            algorithm
        )

    state.route_result = results
    state.route_comparison = results
