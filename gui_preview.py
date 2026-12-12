"""TEMPORARY test window. Everything here is FAKE, only to try the GUI.
The real orders, movement, traffic, AI and scoring come from teammates."""
import heapq
import importlib
import math
import random
from types import SimpleNamespace

import pygame

import ui
from ui import theme


def load_city():
    """Use the Navigation member's real city if it exists."""
    for module in ("navigation.city_map", "map.city_map"):
        try:
            return importlib.import_module(module).create_city()
        except (ImportError, AttributeError):
            pass
    nodes = {f"N{n:02d}": {"position": (100 + (n - 1) % 4 * 200,
                                        80 + (n - 1) // 4 * 160),
                           "type": "Intersection", "name": f"Junction {n}"}
             for n in range(1, 13)}
    nodes["N01"].update(type="Restaurant", name="Burger House")
    nodes["N12"].update(type="Customer", name="Central Mall")
    graph = {n: {} for n in nodes}
    for n in range(1, 13):
        for m in ([n + 1] if n % 4 else []) + ([n + 4] if 8 >= n else []):
            a, b = f"N{n:02d}", f"N{m:02d}"
            for s, e in ((a, b), (b, a)):
                graph[s][e] = {"distance": 5, "base_time": 3,
                               "travel_time": 3}
    return {"nodes": nodes, "graph": graph}


CITY = load_city()
NODES, GRAPH = CITY["nodes"], CITY["graph"]
RESTAURANTS = [n for n, i in NODES.items() if i["type"] == "Restaurant"]
CUSTOMERS = [n for n, i in NODES.items() if i["type"] == "Customer"]
START_NODES = [n for n in ("N10", "N27", "N42") if n in NODES] or \
    list(NODES)[:3]
EDGES = [(a, b) for a in sorted(GRAPH) for b in GRAPH[a] if b > a]
TRAFFIC_EDGES = EDGES[5::9][:8]

state = SimpleNamespace(screen="home", mode="Human", difficulty="Easy",
                        algorithm="A*", hill_climbing_enabled=True,
                        city=CITY, metrics={}, metrics_difficulty=None)


# ---------- FAKE route finding (the real BFS/DFS/A* come from Navigation)
def find_route(start, goal, algorithm):
    """Return the shared result dictionary from the PDF (page 9)."""
    explored, parent = 0, {start: None}
    if algorithm == "A*":      # stand-in: cheapest travel time
        queue, best = [(0, start)], {start: 0}
        while queue:
            cost, here = heapq.heappop(queue)
            if cost > best.get(here, 1e9):
                continue
            explored += 1
            if here == goal:
                break
            for there, road in GRAPH[here].items():
                new = cost + road["travel_time"]
                if best.get(there, 1e9) > new:
                    best[there], parent[there] = new, here
                    heapq.heappush(queue, (new, there))
    else:                      # BFS uses a queue, DFS uses a stack
        waiting = [start]
        while waiting:
            here = waiting.pop(0) if algorithm == "BFS" else waiting.pop()
            explored += 1
            if here == goal:
                break
            for there in sorted(GRAPH[here]):
                if there not in parent:
                    parent[there] = here
                    waiting.append(there)
    if goal not in parent:
        return {"found": False, "path": [], "nodes_explored": explored,
                "distance": None, "travel_time": None}
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    path.reverse()
    roads = [GRAPH[a][b] for a, b in zip(path, path[1:])]
    return {"found": True, "path": path, "nodes_explored": explored,
            "distance": float(sum(r["distance"] for r in roads)),
            "travel_time": float(sum(r["travel_time"] for r in roads))}


def new_shift():
    random.seed(f"shift-{state.difficulty}")    # same orders in both modes
    state.orders, state.ai_logs = [], []
    state.riders = [SimpleNamespace(
        rider_id=i + 1, current_node=node, position=NODES[node]["position"],
        assigned_orders=[], capacity=2, available=True, status="Idle",
        current_path=[], distance_travelled=0.0, target_node=None,
        algorithm=state.algorithm, path_index=0, edge_progress=0.0)
        for i, node in enumerate(START_NODES)]
    state.score, state.elapsed_time, state.time_left = 0, 0.0, 120.0
    state.paused, state.route_result, state.results = False, None, None
    state.selected_order_id = state.selected_rider_id = None


def add_order():
    now = state.elapsed_time
    state.orders.append(SimpleNamespace(
        order_id=101 + len(state.orders),
        restaurant=random.choice(RESTAURANTS),
        customer=random.choice(CUSTOMERS),
        arrival_time=now, deadline=now + 90, status="Pending",
        assigned_rider=None, pickup_time=None, delivery_time=None))


def assign(order_id, rider_id):
    order = next((o for o in state.orders if o.order_id == order_id), None)
    rider = next((r for r in state.riders if r.rider_id == rider_id), None)
    if (order and rider and order.status == "Pending"
            and rider.capacity > len(rider.assigned_orders)):
        order.status, order.assigned_rider = "Assigned", rider_id
        order.algorithm = state.algorithm       # each order keeps its own
        if not rider.assigned_orders:
            rider.algorithm = state.algorithm
        rider.assigned_orders.append(order_id)
        state.ai_logs.append(f"Order #{order_id} given to Rider {rider_id}")


def move(rider, dt):
    """Fake movement: the rider follows the roads of the real city."""
    if not rider.assigned_orders:
        rider.status, rider.current_path, rider.target_node = "Idle", [], None
        return
    order = next(o for o in state.orders
                 if o.order_id == rider.assigned_orders[0])
    collected = order.status == "Collected"
    rider.status = "Delivering" if collected else "Picking Up"
    target = order.customer if collected else order.restaurant
    if rider.target_node != target:
        rider.algorithm = getattr(order, "algorithm", rider.algorithm)
        route = find_route(rider.current_node, target, rider.algorithm)
        rider.current_path, rider.path_index = route["path"], 0
        rider.target_node = target
    remaining = 130 * dt                      # pixels this frame
    while remaining > 0 and len(rider.current_path) - 1 > rider.path_index:
        here = rider.current_path[rider.path_index]
        there = rider.current_path[rider.path_index + 1]
        x, y = rider.position
        tx, ty = NODES[there]["position"]
        gap = math.hypot(tx - x, ty - y)
        if gap > remaining:
            rider.position = (x + (tx - x) * remaining / gap,
                              y + (ty - y) * remaining / gap)
            return
        remaining -= gap
        rider.position, rider.current_node = (tx, ty), there
        rider.path_index += 1
        rider.distance_travelled += GRAPH[here][there]["distance"]
    if rider.current_node != target:
        return
    rider.target_node = None                  # arrived
    if not collected:
        order.status, order.pickup_time = "Collected", state.elapsed_time
    else:
        order.status, order.delivery_time = "Delivered", state.elapsed_time
        rider.assigned_orders.remove(order.order_id)
        state.score += 100 if order.deadline >= state.elapsed_time else 30
        state.ai_logs.append(f"Order #{order.order_id} delivered")


def end_shift():
    done = [o for o in state.orders if o.status == "Delivered"]
    on_time = sum(o.deadline >= o.delivery_time for o in done)
    distance = round(sum(r.distance_travelled for r in state.riders))
    missed = len(state.orders) - len(done)
    average = (round(sum(o.delivery_time - o.arrival_time for o in done)
                     / len(done), 1) if done else 0)
    state.score -= 50 * missed + distance
    state.results = {"score": state.score, "total_orders": len(state.orders),
                     "on_time": on_time, "late": len(done) - on_time,
                     "undelivered": missed, "avg_delivery_time": average,
                     "distance": distance}
    if state.metrics_difficulty != state.difficulty:
        state.metrics = {}                  # only same-level shifts compare
    state.metrics_difficulty = state.difficulty
    state.metrics[state.mode] = dict(state.results)
    state.screen = "results"


def update(dt):
    if state.screen != "game" or state.paused:
        return
    state.elapsed_time += dt
    state.time_left -= dt
    gap = {"Easy": 22, "Medium": 15, "Hard": 10}[state.difficulty]
    if 1 + state.elapsed_time // gap > len(state.orders):
        add_order()
    phase = int(state.elapsed_time // 15) % 2     # fake changing traffic
    for i, (a, b) in enumerate(TRAFFIC_EDGES):
        factor = (2.0 if i % 2 else 1.5) if phase else 1.0
        for first, second in ((a, b), (b, a)):
            GRAPH[first][second]["travel_time"] = (
                GRAPH[first][second]["base_time"] * factor)
    if state.mode == "AI":      # stand-in for CSP: rider with most space
        for order in state.orders:
            if order.status == "Pending":
                free = [r for r in state.riders
                        if r.capacity > len(r.assigned_orders)]
                if free:
                    assign(order.order_id, min(
                        free, key=lambda r: len(r.assigned_orders)).rider_id)
    for rider in state.riders:
        move(rider, dt)
    if 0 >= state.time_left:
        end_shift()


def compare_routes():
    """Fake 'Compare Routes' for the selected rider and order."""
    rider = next((r for r in state.riders
                  if r.rider_id == state.selected_rider_id), state.riders[0])
    order = next((o for o in state.orders
                  if o.order_id == state.selected_order_id), None)
    goal = order.customer if order else CUSTOMERS[0]
    state.route_result = {name: find_route(rider.current_node, goal, name)
                          for name in ("BFS", "DFS", "A*")}


def apply_action(action):
    """Pretend to be the integration member."""
    name = action["action"]
    if name == "start_game":
        if state.screen == "home":
            state.screen = "setup"
        else:
            new_shift()
            state.screen = "game"
    elif name == "restart_game":
        if action.get("mode") in ("Human", "AI"):    # "Play AI shift" etc.
            state.mode = action["mode"]
            if state.mode == "AI":
                state.algorithm = "A*"
        new_shift()
        state.screen = "game"
    elif name == "show_help":
        state.screen = "help"
    elif name == "go_home":
        state.screen, state.paused = "home", False
    elif name in ("select_human", "select_ai"):
        state.mode = "Human" if name == "select_human" else "AI"
        if state.mode == "AI":
            state.algorithm = "A*"      # AI Mode always uses A*
    elif name in ("select_easy", "select_medium", "select_hard"):
        state.difficulty = name.replace("select_", "").title()
    elif name in ("select_bfs", "select_dfs", "select_astar"):
        state.algorithm = {"select_bfs": "BFS", "select_dfs": "DFS",
                           "select_astar": "A*"}[name]
        if state.selected_order_id is not None:
            compare_routes()            # show this route on the map now
    elif name == "toggle_hill_climbing":
        state.hill_climbing_enabled = not state.hill_climbing_enabled
    elif name == "select_order":
        state.selected_order_id = action["order_id"]
    elif name == "select_rider":
        state.selected_rider_id = action["rider_id"]
    elif name == "assign_order":
        assign(action["order_id"], action["rider_id"])
    elif name == "change_priority":      # move that order to the front
        for rider in state.riders:
            if action["order_id"] in rider.assigned_orders:
                rider.assigned_orders.remove(action["order_id"])
                rider.assigned_orders.insert(0, action["order_id"])
    elif name == "compare_routes":
        compare_routes()
    elif name == "pause_game":
        state.paused = True
    elif name == "resume_game":
        state.paused = False
    elif name == "end_shift":
        end_shift()


def main():
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Rider Rush - GUI preview (FAKE DATA)")
    clock = pygame.time.Clock()
    new_shift()
    drawers = {"home": ui.draw_home_screen, "help": ui.draw_help_screen,
               "setup": ui.draw_setup_screen, "game": ui.draw_game_screen,
               "results": ui.draw_results_screen,
               "comparison": ui.draw_results_screen}
    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            action = ui.handle_event(event, state)
            if action:
                print(action)
                if action["action"] == "exit_game":
                    running = False
                apply_action(action)
        update(dt)
        drawers[state.screen](screen, state)
        if state.screen in ("game", "results"):
            theme.draw_text(screen, "PREVIEW: FAKE DATA", (1200, 710), 12,
                            theme.GRAY, center=True)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()