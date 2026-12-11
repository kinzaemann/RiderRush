"""Order cards, rider cards, map overlays and the stand-in map."""
import math

import pygame

from ui import theme

ORDERS_RECT = pygame.Rect(880, 110, 380, 280)
RIDERS_RECT = pygame.Rect(880, 410, 380, 180)
STATUS_COLORS = {"Pending": theme.DFS_COLOR, "Assigned": theme.BFS_COLOR,
                 "Collected": theme.CUSTOMER_COLOR,
                 "Delivered": theme.ASTAR_COLOR}
ALGORITHM_COLORS = {"BFS": theme.BFS_COLOR, "DFS": theme.DFS_COLOR,
                    "A*": theme.ASTAR_COLOR}
RIDER_COLORS = {"Idle": theme.GRAY, "Picking Up": theme.ORANGE,
                "Delivering": theme.CUSTOMER_COLOR}
VISIBLE_ORDERS = 3

# map look
GROUND = (166, 204, 178)
SIDEWALK = (221, 226, 212)
SHADOW = (176, 186, 168)
ROAD = (66, 78, 96)
CURB = (193, 205, 209)
ROAD_WIDTH, CURB_WIDTH = 27, 31
CELL = 15                           # a block starts 15 px from a road centre
LANES = (4.0, 9.5, 14.0)            # distance of each rider's lane from centre
LIT, UNLIT = (255, 236, 160), (150, 180, 205)
WOODS = (122, 75, 50)
BODIES = [(232, 213, 181), (173, 195, 211), (232, 199, 160), (214, 205, 190)]
ROOFS = [(181, 84, 63), (96, 110, 140), (150, 86, 72), (120, 120, 128)]
_layer = {"surface": None}


def node_name(state, node_id):
    nodes = (state.city or {}).get("nodes", {})
    return nodes.get(node_id, {}).get("name", node_id)


def open_orders(state):
    return [o for o in state.orders if o.status != "Delivered"]


def rider_algorithm(state, rider):
    """The algorithm of the order the rider is serving right now."""
    for order_id in rider.assigned_orders[:1]:
        order = next((o for o in state.orders if o.order_id == order_id),
                     None)
        if order is not None and getattr(order, "algorithm", None):
            return order.algorithm
    return getattr(rider, "algorithm", None) or state.algorithm


def _text_right(surface, text, right, y, size, color):
    width = theme.get_font(size).size(text)[0]
    theme.draw_text(surface, text, (right - width, y), size, color)


# ------------------------------------------------------------------ orders
def _find_order(state):
    return next((o for o in state.orders
                 if o.order_id == state.selected_order_id), None)


def _step_row(surface, x, y, number, color, text, state_of):
    """One numbered step. state_of: 'done', 'now' or 'next'."""
    pygame.draw.circle(surface, color if state_of != "done" else theme.BORDER,
                       (x + 8, y + 9), 8)
    theme.draw_text(surface, number, (x + 8, y + 9), 13, theme.BACKGROUND,
                    True, True)
    theme.draw_text(surface, text, (x + 24, y),
                    theme.SMALL_SIZE,
                    theme.GRAY if state_of == "done" else theme.TEXT,
                    state_of == "now")


def _draw_info_card(surface, state):
    """The 'selected order' card at the bottom of the orders panel."""
    rect = pygame.Rect(890, 300, 360, 84)
    order = _find_order(state)
    if order is None:
        theme.draw_panel(surface, rect, theme.BACKGROUND, theme.BORDER)
        theme.draw_text(surface, "Click an order to see its steps",
                        (rect.centerx, rect.y + 28), theme.SMALL_SIZE,
                        theme.GRAY, center=True)
        theme.draw_text(surface, "On the map: 1 = pick up, 2 = deliver",
                        (rect.centerx, rect.y + 54), theme.SMALL_SIZE,
                        theme.GRAY, center=True)
        return
    rider = next((r for r in state.riders
                  if r.rider_id == order.assigned_rider), None)
    algo = rider_algorithm(state, rider) if rider else None
    color = ALGORITHM_COLORS.get(algo, theme.ORANGE)
    theme.draw_panel(surface, rect, theme.BACKGROUND, color)
    left = order.deadline - state.elapsed_time
    theme.draw_text(surface, f"Order #{order.order_id}",
                    (rect.x + 12, rect.y + 5), theme.SMALL_SIZE, bold=True)
    if rider:
        theme.draw_text(surface, f"Rider {rider.rider_id}  \u00b7  {algo}",
                        (rect.x + 128, rect.y + 5), theme.SMALL_SIZE, color,
                        True)
    else:
        theme.draw_text(surface, "Not assigned yet",
                        (rect.x + 128, rect.y + 5), theme.SMALL_SIZE,
                        theme.GRAY)
    _text_right(surface, "LATE" if 0 >= left else f"{int(left)}s left",
                rect.right - 12, rect.y + 5, theme.SMALL_SIZE,
                theme.TRAFFIC_COLOR if 10 >= left else theme.GRAY)
    picked = order.status in ("Collected", "Delivered")
    one = "done" if picked else ("now" if order.status == "Assigned"
                                 else "next")
    two = ("done" if order.status == "Delivered" else
           "now" if order.status == "Collected" else "next")
    _step_row(surface, rect.x + 12, rect.y + 31, 1, theme.RESTAURANT_COLOR,
              f"Pick up: {node_name(state, order.restaurant)}", one)
    _step_row(surface, rect.x + 12, rect.y + 57, 2, theme.CUSTOMER_COLOR,
              f"Deliver: {node_name(state, order.customer)}", two)


def draw_orders(surface, state, scroll):
    """Draw the order list. Returns [(rect, order_id)] for clicking."""
    theme.draw_panel(surface, ORDERS_RECT)
    orders = open_orders(state)
    theme.draw_text(surface, f"Orders ({len(orders)})", (896, 116),
                    theme.BODY_SIZE, bold=True)
    more = len(orders) - VISIBLE_ORDERS
    if more > 0:
        _text_right(surface, f"scroll: {more} more", 1244, 120,
                    theme.SMALL_SIZE, theme.GRAY)
    if not orders:
        theme.draw_text(surface, "No active orders", (1070, 220),
                        color=theme.GRAY, center=True)
    hits = []
    for i, order in enumerate(orders[scroll:scroll + VISIBLE_ORDERS]):
        rect = pygame.Rect(890, 146 + i * 50, 360, 46)
        chosen = order.order_id == state.selected_order_id
        status_color = STATUS_COLORS.get(order.status, theme.TEXT)
        theme.draw_panel(surface, rect, theme.BACKGROUND,
                         theme.ORANGE if chosen else theme.BORDER)
        pygame.draw.rect(surface, status_color,
                         (rect.x + 1, rect.y + 7, 4, rect.height - 14),
                         border_radius=2)
        left = order.deadline - state.elapsed_time
        urgent = 10 >= left
        time_text = "LATE" if 0 >= left else f"{int(left)}s left"
        rider = ("" if order.assigned_rider is None
                 else f"  Rider {order.assigned_rider}")
        theme.draw_text(surface, f"#{order.order_id}",
                        (rect.x + 14, rect.y + 3), theme.SMALL_SIZE,
                        bold=True)
        theme.draw_text(surface, order.status + rider,
                        (rect.x + 72, rect.y + 3), theme.SMALL_SIZE,
                        status_color)
        _text_right(surface, time_text, rect.right - 10, rect.y + 3,
                    theme.SMALL_SIZE,
                    theme.TRAFFIC_COLOR if urgent else theme.GRAY)
        route = (f"{node_name(state, order.restaurant)} > "
                 f"{node_name(state, order.customer)}")
        theme.draw_text(surface, route[:42], (rect.x + 14, rect.y + 20),
                        theme.SMALL_SIZE, theme.GRAY)
        total = max(order.deadline - order.arrival_time, 1)
        width = int(336 * max(0, min(1, left / total)))
        pygame.draw.rect(surface, theme.BORDER,
                         (rect.x + 14, rect.bottom - 6, 336, 3),
                         border_radius=1)
        pygame.draw.rect(surface,
                         theme.TRAFFIC_COLOR if urgent else theme.ASTAR_COLOR,
                         (rect.x + 14, rect.bottom - 6, width, 3),
                         border_radius=1)
        hits.append((rect, order.order_id))
    _draw_info_card(surface, state)
    return hits


# ------------------------------------------------------------------ riders
def draw_riders(surface, state):
    """Draw the riders. Returns [(rect, rider_id)] for clicking."""
    theme.draw_panel(surface, RIDERS_RECT)
    theme.draw_text(surface, "Riders", (896, 415), theme.BODY_SIZE, bold=True)
    hits = []
    for i, rider in enumerate(state.riders[:3]):
        rect = pygame.Rect(890, 446 + i * 46, 360, 42)
        chosen = rider.rider_id == state.selected_rider_id
        theme.draw_panel(surface, rect, theme.BACKGROUND,
                         theme.ORANGE if chosen else theme.BORDER)
        algo = rider_algorithm(state, rider)
        algo_color = ALGORITHM_COLORS.get(algo, theme.GRAY)
        status_color = RIDER_COLORS.get(rider.status, theme.GRAY)
        centre = (rect.x + 24, rect.centery)
        pygame.draw.circle(surface, algo_color, centre, 14)
        pygame.draw.circle(surface, theme.TEXT, centre, 10)
        theme.draw_text(surface, rider.rider_id, centre, theme.SMALL_SIZE,
                        theme.BACKGROUND, True, True)
        load = len(rider.assigned_orders)
        full = load >= rider.capacity
        theme.draw_text(surface, f"Rider {rider.rider_id}",
                        (rect.x + 48, rect.y + 3), theme.SMALL_SIZE,
                        bold=True)
        if rider.assigned_orders:
            theme.draw_text(surface, algo, (rect.x + 48, rect.y + 21), 14,
                            algo_color, True)
            width = theme.get_font(14, True).size(algo)[0]
            theme.draw_text(surface, rider.status,
                            (rect.x + 56 + width, rect.y + 21), 14,
                            status_color)
        else:
            theme.draw_text(surface, rider.status, (rect.x + 48, rect.y + 21),
                            14, status_color)
        for slot in range(rider.capacity):
            slot_color = theme.ORANGE if load > slot else theme.BORDER
            pygame.draw.rect(surface, slot_color,
                             (rect.x + 218 + slot * 34, rect.y + 16, 28, 10),
                             border_radius=4)
        label = f"{load}/{rider.capacity}" + (" FULL" if full else "")
        theme.draw_text(surface, label, (rect.x + 292, rect.y + 11),
                        theme.SMALL_SIZE,
                        theme.TRAFFIC_COLOR if full else theme.TEXT)
        hits.append((rect, rider.rider_id))
    return hits


# ------------------------------------------------- pins and buildings
def _pin(surface, kind, center, radius, color):
    """A round map marker with a little burger or house inside."""
    x, y = center
    k = radius / 15

    def box(dx, dy, w, h):
        return pygame.Rect(round(x + dx * k), round(y + dy * k),
                           max(1, round(w * k)), max(1, round(h * k)))

    pygame.draw.circle(surface, theme.TEXT, (x, y), radius + 2)
    pygame.draw.circle(surface, color, (x, y), radius)
    if kind == "Restaurant":                        # a little burger
        pygame.draw.ellipse(surface, theme.TEXT, box(-8, -8, 16, 10))
        pygame.draw.rect(surface, theme.BACKGROUND, box(-9, 2, 18, 3),
                         border_radius=1)
        pygame.draw.rect(surface, theme.TEXT, box(-8, 6, 16, 3),
                         border_radius=2)
    else:                                           # house with a roof
        pygame.draw.polygon(surface, theme.TEXT, [
            (round(x - 9 * k), round(y - 1 * k)),
            (x, round(y - 9 * k)), (round(x + 9 * k), round(y - 1 * k))])
        pygame.draw.rect(surface, theme.TEXT, box(-6, -1, 12, 8))
        pygame.draw.rect(surface, color, box(-2, 2, 4, 5))


def _shade(s, x, y, w, h):
    pygame.draw.rect(s, SHADOW, (x + 2, y + 3, w, h), border_radius=3)


def _house(s, x, y, w, h, body, roof):
    top = y + int(h * 0.42)
    _shade(s, x, top, w, h - (top - y))
    pygame.draw.polygon(s, roof, [(x - 2, top), (x + w // 2, y),
                                  (x + w + 2, top)])
    pygame.draw.rect(s, body, (x + 2, top, w - 4, h - (top - y)))
    pygame.draw.rect(s, WOODS, (x + w // 2 - 3, y + h - 10, 6, 10))
    pygame.draw.rect(s, LIT, (x + 5, top + 4, 5, 5))
    pygame.draw.rect(s, LIT, (x + w - 10, top + 4, 5, 5))


def _shop(s, x, y, w, h, body):
    _shade(s, x, y + 6, w, h - 6)
    pygame.draw.rect(s, (27, 35, 51), (x + w // 4, y, w // 2, 6),
                     border_radius=2)
    pygame.draw.rect(s, body, (x, y + 6, w, h - 6))
    pygame.draw.rect(s, (239, 68, 68), (x - 1, y + 6, w + 2, 9))
    for sx in range(x - 1, x + w, 8):
        pygame.draw.rect(s, (255, 255, 255),
                         (sx, y + 6, min(4, x + w + 1 - sx), 9))
    pygame.draw.rect(s, (191, 227, 240), (x + 4, y + 18, w - 24, h - 22))
    pygame.draw.rect(s, WOODS, (x + w - 14, y + h - 12, 9, 12))


def _apartments(s, x, y, w, h, body):
    _shade(s, x, y + 4, w, h - 4)
    pygame.draw.rect(s, body, (x, y + 4, w, h - 4))
    pygame.draw.rect(s, (96, 122, 140), (x - 1, y, w + 2, 5))
    for j, wy in enumerate(range(y + 9, y + h - 5, 9)):
        for i, wx in enumerate(range(x + 6, x + w - 8, 11)):
            pygame.draw.rect(s, LIT if (i + j) % 2 == 0 else UNLIT,
                             (wx, wy, 6, 5))


def _office(s, x, y, w, h):
    _shade(s, x, y + 4, w, h - 4)
    pygame.draw.rect(s, (143, 163, 184), (x, y + 4, w, h - 4))
    pygame.draw.rect(s, (96, 122, 140), (x - 1, y, w + 2, 5))
    for wy in range(y + 9, y + h - 10, 9):
        pygame.draw.rect(s, (207, 232, 245), (x + 5, wy, w - 10, 5))
    pygame.draw.rect(s, (59, 66, 82), (x + w // 2 - 5, y + h - 8, 10, 8))


def _tower(s, x, y, w, h, body):
    tw = min(w, 28)
    tx = x + (w - tw) // 2
    _shade(s, tx, y + 3, tw, h - 3)
    pygame.draw.line(s, (96, 122, 140), (tx + tw // 2, y - 3),
                     (tx + tw // 2, y + 2), 2)
    pygame.draw.rect(s, body, (tx, y + 3, tw, h - 3))
    pygame.draw.rect(s, (96, 122, 140), (tx - 1, y, tw + 2, 5))
    for j, wy in enumerate(range(y + 8, y + h - 5, 9)):
        for i, wx in enumerate((tx + 5, tx + tw - 11)):
            pygame.draw.rect(s, LIT if (i + j) % 3 else UNLIT,
                             (wx, wy, 6, 5))


def _park(s, x, y, w, h, pond):
    pygame.draw.rect(s, (143, 199, 154), (x, y, w, h), border_radius=7)
    if pond:
        pygame.draw.ellipse(s, (142, 201, 230),
                            (x + w // 2 - 13, y + h - 14, 26, 9))
    for fx, fy, r in ((0.24, 0.42, 7), (0.74, 0.38, 9)):
        cx, cy = x + int(w * fx), y + int(h * fy)
        pygame.draw.rect(s, WOODS, (cx - 2, cy, 4, r + 2))
        pygame.draw.circle(s, (79, 157, 105) if 8 > r else (63, 138, 88),
                           (cx, cy), r)


def _grid(city):
    nodes = city["nodes"]
    xs = sorted({n["position"][0] for n in nodes.values()})
    ys = sorted({n["position"][1] for n in nodes.values()})
    return (xs, ys) if len(xs) * len(ys) == len(nodes) else None


def _blocks(base, grid):
    xs, ys = grid
    for row in range(len(ys) - 1):
        for col in range(len(xs) - 1):
            cell = pygame.Rect(xs[col] + CELL, ys[row] + CELL,
                               xs[col + 1] - xs[col] - 2 * CELL,
                               ys[row + 1] - ys[row] - 2 * CELL)
            # Paint over whatever was there first, so nothing shows through.
            pygame.draw.rect(base, GROUND, cell.inflate(12, 12))
            pygame.draw.rect(base, SIDEWALK, cell.inflate(-2, -2),
                             border_radius=8)
            x, y = cell.x + 6, cell.y + 6
            w, h = cell.w - 12, cell.h - 12
            style = (row * 5 + col * 3) % 7
            shade = (row + col) % 4
            body, roof = BODIES[shade], ROOFS[shade]
            if style in (0, 1):                     # two houses
                half = (w - 4) // 2
                _house(base, x, y, half, h, body, roof)
                _house(base, x + half + 4, y, half, h,
                       BODIES[(shade + 1) % 4], ROOFS[(shade + 2) % 4])
            elif style == 2:
                _shop(base, x + 3, y, w - 6, h, body)
            elif style == 3:
                _apartments(base, x + 3, y, w - 6, h, body)
            elif style == 4:
                _office(base, x + 3, y, w - 6, h)
            elif style == 5:
                _tower(base, x, y, w, h, BODIES[1])
            else:
                _park(base, x, y, w, h, (row + col) % 2 == 0)


def _roads(base, city):
    nodes, graph = city["nodes"], city["graph"]
    edges = [(nodes[a]["position"], nodes[b]["position"])
             for a, roads in graph.items() for b in roads if b > a]
    for width, color in ((CURB_WIDTH, CURB), (ROAD_WIDTH, ROAD)):
        for p1, p2 in edges:
            pygame.draw.line(base, color, p1, p2, width)
        for info in nodes.values():
            pygame.draw.circle(base, color, info["position"], width // 2)
    for p1, p2 in edges:                            # dashed centre line
        length = math.dist(p1, p2)
        if 44 > length:
            continue
        ux, uy = (p2[0] - p1[0]) / length, (p2[1] - p1[1]) / length
        d = 20
        while length - 20 > d + 8:
            pygame.draw.line(base, (226, 231, 236),
                             (p1[0] + ux * d, p1[1] + uy * d),
                             (p1[0] + ux * (d + 8), p1[1] + uy * (d + 8)), 2)
            d += 15
    for info in nodes.values():
        if info["type"] == "Intersection":
            pygame.draw.circle(base, theme.TEXT, info["position"], 6)
            pygame.draw.circle(base, (51, 65, 83), info["position"], 4)


def draw_ground(base, city):
    """Blocks, buildings and wide roads. Drawn once, then kept."""
    grid = _grid(city)
    if grid:
        _blocks(base, grid)
    _roads(base, city)


_pins = {"city": None, "sprites": []}


def draw_pins(base, city):
    """Restaurant (burger) and customer (house) markers.
    Each pin is drawn once, then the finished picture is reused."""
    if _pins["city"] is not city:
        colors = {"Restaurant": theme.RESTAURANT_COLOR,
                  "Customer": theme.CUSTOMER_COLOR}
        sprites = []
        for info in city["nodes"].values():
            if info["type"] in colors:
                sprite = pygame.Surface((32, 32), pygame.SRCALPHA)
                _pin(sprite, info["type"], (16, 16), 13, colors[info["type"]])
                x, y = info["position"]
                sprites.append((sprite, (x - 16, y - 16)))
        _pins.update(city=city, sprites=sprites)
    for sprite, corner in _pins["sprites"]:
        base.blit(sprite, corner)


# ------------------------------------------------------- lines on the map
def _offset(points, distance):
    """Slide a line sideways (to the right of travel) with clean corners."""
    if 2 > len(points):
        return list(points)
    normals = []
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1
        normals.append((-dy / length, dx / length))
    out = [(points[0][0] + normals[0][0] * distance,
            points[0][1] + normals[0][1] * distance)]
    for i in range(1, len(points) - 1):
        n1, n2 = normals[i - 1], normals[i]
        dot = n1[0] * n2[0] + n1[1] * n2[1]
        if dot > -0.9:
            k = distance / (1 + dot)
            move = ((n1[0] + n2[0]) * k, (n1[1] + n2[1]) * k)
        else:
            move = (n1[0] * distance, n1[1] * distance)
        out.append((points[i][0] + move[0], points[i][1] + move[1]))
    out.append((points[-1][0] + normals[-1][0] * distance,
                points[-1][1] + normals[-1][1] * distance))
    return out


def _walk(points, step, phase):
    """Yield (x, y, ux, uy) every `step` pixels along a line."""
    start = 0.0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        if length == 0:
            continue
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        d = (phase - start) % step
        while length > d:
            yield a[0] + ux * d, a[1] + uy * d, ux, uy
            d += step
        start += length


def _dashed(surface, color, points, width, dash, gap, phase=0.0):
    period = dash + gap
    walked = 0.0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        if length == 0:
            continue
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        d = 0.0
        while length > d:
            t = (walked + d + phase) % period
            if dash > t:
                end = min(length, d + dash - t)
                pygame.draw.line(surface, color,
                                 (a[0] + ux * d, a[1] + uy * d),
                                 (a[0] + ux * end, a[1] + uy * end), width)
                d = end
            else:
                d += period - t
        walked += length


def _joins(surface, color, points, width):
    for p in points:
        pygame.draw.circle(surface, color, (round(p[0]), round(p[1])),
                           width // 2)


def _draw_route(surface, points, algorithm, strong, ticks, alpha=None):
    """BFS = solid line, DFS = dashes, A* = line with white dots."""
    color = ALGORITHM_COLORS.get(algorithm, theme.ORANGE)
    white = theme.TEXT
    if alpha is not None:
        color, white = (*color, alpha), (*white, alpha)
    if strong:
        outline = theme.TEXT
        pygame.draw.lines(surface, outline, False, points, 13)
        _joins(surface, outline, points, 13)
        if algorithm == "DFS":
            _dashed(surface, color, points, 8, 15, 9, ticks / 30)
        else:
            pygame.draw.lines(surface, color, False, points, 8)
            _joins(surface, color, points, 8)
        if algorithm == "A*":
            for x, y, _, _ in _walk(points, 14, 0):
                pygame.draw.circle(surface, white, (round(x), round(y)), 2)
        for x, y, ux, uy in _walk(points, 46, ticks / 22):
            tip = (x + ux * 6, y + uy * 6)
            left = (x - ux * 4 - uy * 5, y - uy * 4 + ux * 5)
            right = (x - ux * 4 + uy * 5, y - uy * 4 - ux * 5)
            pygame.draw.polygon(surface, theme.BACKGROUND, [tip, left, right])
    else:
        if algorithm == "DFS":
            _dashed(surface, color, points, 4, 11, 8, 0)
        else:
            pygame.draw.lines(surface, color, False, points, 4)
            _joins(surface, color, points, 4)
        if algorithm == "A*":
            for x, y, _, _ in _walk(points, 12, 0):
                pygame.draw.circle(surface, white, (round(x), round(y)), 1)


def _rider_line(state, rider, lane):
    """The part of the route the rider still has to ride, in its lane."""
    nodes = state.city["nodes"]
    path = list(getattr(rider, "current_path", None) or [])
    ahead = path[getattr(rider, "path_index", 0) + 1:]
    points = [tuple(rider.position)]
    for node_id in ahead:
        if node_id in nodes:
            p = nodes[node_id]["position"]
            if math.dist(p, points[-1]) > 0.5:
                points.append(p)
    return _offset(points, lane) if len(points) > 1 else []


def _heavy_roads(state):
    nodes, graph = state.city["nodes"], state.city["graph"]
    for a, roads in graph.items():
        for b, road in roads.items():
            if b > a:
                worse = max(road, graph[b].get(a, road),
                            key=lambda r: r["travel_time"] / r["base_time"])
                ratio = worse["travel_time"] / max(worse["base_time"], 0.01)
                if ratio >= 1.8:
                    yield nodes[a]["position"], nodes[b]["position"]


def _chip(area, text, color, rect):
    pygame.draw.rect(area, theme.BACKGROUND, rect, border_radius=9)
    pygame.draw.rect(area, color, rect, 2, border_radius=9)
    theme.draw_text(area, text, rect.center, 13, theme.TEXT, True, True)


def _free_spot(centre, size, taken, bounds):
    """The first place around `centre` where a label of `size` is not on
    top of anything else."""
    w, h = size
    for dx, dy in ((0, -30), (0, 30), (46, 0), (-46, 0), (40, -26),
                   (-40, -26), (40, 26), (-40, 26), (0, -48), (0, 48)):
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (centre[0] + dx, centre[1] + dy)
        if bounds.contains(rect) and rect.collidelist(taken) == -1:
            return rect
    rect = pygame.Rect(0, 0, w, h)
    rect.center = (centre[0], centre[1] - 30)
    rect.clamp_ip(bounds)
    return rect


def _legend_line(box, kind, color, x, y):
    if kind == "BFS":
        pygame.draw.line(box, color, (x, y), (x + 22, y), 4)
    elif kind == "DFS":
        _dashed(box, color, [(x, y), (x + 22, y)], 4, 7, 4)
    else:
        pygame.draw.line(box, color, (x, y), (x + 22, y), 5)
        for dx in (4, 11, 18):
            pygame.draw.circle(box, theme.TEXT, (x + dx, y), 1)


_key = {"box": None}


def _draw_legend(area):
    """The key, in the empty strip at the bottom of the map."""
    if _key["box"] is None:
        _key["box"] = _legend_box()
    return area.blit(_key["box"], (16, area.get_height() - 26))


def _legend_box():
    font = theme.get_font(13, True)
    items = [("pin", "Restaurant", theme.RESTAURANT_COLOR),
             ("pin", "Customer", theme.CUSTOMER_COLOR),
             ("bar", "Heavy traffic", theme.TRAFFIC_COLOR),
             ("line", "BFS", theme.BFS_COLOR),
             ("line", "DFS", theme.DFS_COLOR),
             ("line", "A*", theme.ASTAR_COLOR)]
    widths = [(24 if k == "pin" else 30) + font.size(t)[0] + 16
              for k, t, _ in items]
    box = pygame.Surface((sum(widths) + 12, 20), pygame.SRCALPHA)
    pygame.draw.rect(box, (*theme.BACKGROUND, 240), box.get_rect(),
                     border_radius=10)
    x = 14
    for (kind, text, color), width in zip(items, widths):
        if kind == "pin":
            _pin(box, text, (x + 8, 10), 7, color)
            gap = 22
        elif kind == "bar":
            pygame.draw.rect(box, color, (x, 7, 20, 6), border_radius=3)
            gap = 28
        else:
            _legend_line(box, text, color, x, 10)
            gap = 30
        box.blit(font.render(text, True, theme.TEXT), (x + gap, 2))
        x += width
    return box


def draw_map_layer(area, state):
    """Traffic, routes, riders and key, drawn on top of the cached map.
    `area` is the 840 x 480 map surface."""
    nodes = state.city["nodes"]
    ticks = pygame.time.get_ticks()
    order = _find_order(state)
    focus = next((r for r in state.riders
                  if r.rider_id == state.selected_rider_id), None)
    if focus is None and order is not None:
        focus = next((r for r in state.riders
                      if r.rider_id == order.assigned_rider), None)

    heavy = list(_heavy_roads(state))
    lines = {}
    for index, rider in enumerate(state.riders):
        lines[rider.rider_id] = _rider_line(
            state, rider, LANES[min(index, len(LANES) - 1)])
    others = [r for r in state.riders
              if lines[r.rider_id] and r is not focus]
    if heavy or others:           # nothing to draw = skip the big layer
        if _layer["surface"] is None or _layer["surface"].get_size() != \
                area.get_size():
            _layer["surface"] = pygame.Surface(area.get_size(),
                                               pygame.SRCALPHA)
        layer = _layer["surface"]
        layer.fill((0, 0, 0, 0))
        for p1, p2 in heavy:      # traffic, stopping short of the pins
            length = math.dist(p1, p2) or 1
            cut = 18 if length > 44 else 0
            ux, uy = (p2[0] - p1[0]) / length, (p2[1] - p1[1]) / length
            pygame.draw.line(layer, (*theme.TRAFFIC_COLOR, 150),
                             (p1[0] + ux * cut, p1[1] + uy * cut),
                             (p2[0] - ux * cut, p2[1] - uy * cut), 24)
        for rider in others:                            # the other riders
            _draw_route(layer, lines[rider.rider_id],
                        rider_algorithm(state, rider), False, ticks,
                        alpha=225)
        area.blit(layer, (0, 0))
    for p1, p2 in heavy:                                # warning signs
        mid = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
        pygame.draw.circle(area, theme.TEXT, mid, 11)
        pygame.draw.circle(area, theme.TRAFFIC_COLOR, mid, 9)
        theme.draw_text(area, "!", mid, theme.SMALL_SIZE, theme.TEXT, True,
                        True)

    if focus is not None and lines.get(focus.rider_id):  # the chosen rider
        _draw_route(area, lines[focus.rider_id],
                    rider_algorithm(state, focus), True, ticks)
    else:                                               # a route preview
        preview = ((state.route_result or {}).get(state.algorithm)
                   or {}).get("path") or []
        points = [nodes[n]["position"] for n in preview if n in nodes]
        if len(points) > 1:
            _draw_route(area, _offset(points, LANES[0]), state.algorithm,
                        True, ticks)

    draw_pins(area, state.city)             # pins stay on top of the routes
    if order:                                           # 1 and 2 on the pins
        pulse = 2 * math.sin(ticks / 180)
        stops = ((order.restaurant, theme.RESTAURANT_COLOR, "1"),
                 (order.customer, theme.CUSTOMER_COLOR, "2"))
        for node_id, color, number in stops:
            if node_id in nodes:
                x, y = nodes[node_id]["position"]
                pygame.draw.circle(area, theme.TEXT, (x, y),
                                   int(21 + pulse), 3)
                pygame.draw.circle(area, theme.BACKGROUND, (x + 13, y - 13),
                                   9)
                pygame.draw.circle(area, color, (x + 13, y - 13), 7)
                theme.draw_text(area, number, (x + 13, y - 13), 13,
                                theme.BACKGROUND, True, True)

    pins = [pygame.Rect(info["position"][0] - 18, info["position"][1] - 18,
                        36, 36) for info in nodes.values()
            if info["type"] != "Intersection"]
    bounds = area.get_rect().inflate(-6, -6)
    taken = list(pins)
    markers = []
    for index, rider in enumerate(state.riders):        # rider markers
        points = lines[rider.rider_id]
        x, y = points[0] if points else rider.position
        if points:                          # stay just ahead of a pin
            ux = points[1][0] - points[0][0]
            uy = points[1][1] - points[0][1]
            length = math.hypot(ux, uy) or 1
            for pin in pins:
                gap = math.dist((x, y), pin.center)
                if 24 > gap:
                    x += ux / length * (24 - gap)
                    y += uy / length * (24 - gap)
        markers.append((rider, (round(x), round(y))))
        taken.append(pygame.Rect(round(x) - 13, round(y) - 13, 26, 26))
    taken.append(_draw_legend(area))        # key first, so riders sit on top
    for rider, (x, y) in markers:
        algo = rider_algorithm(state, rider)
        busy = bool(rider.assigned_orders)
        color = ALGORITHM_COLORS.get(algo, theme.GRAY) if busy else theme.GRAY
        if rider is focus:
            pygame.draw.circle(area, theme.TEXT, (x, y),
                               int(19 + 2 * math.sin(ticks / 150)), 2)
        pygame.draw.circle(area, theme.BACKGROUND, (x, y), 14)
        pygame.draw.circle(area, color, (x, y), 12)
        pygame.draw.circle(area, theme.TEXT, (x, y), 8)
        theme.draw_text(area, rider.rider_id, (x, y), 13, theme.BACKGROUND,
                        True, True)
    for rider, (x, y) in markers:                       # name tags
        busy = bool(rider.assigned_orders)
        if not busy:                    # idle riders keep just their number
            continue
        algo = rider_algorithm(state, rider) if busy else "idle"
        text = f"R{rider.rider_id} {algo}"
        size = (theme.get_font(13, True).size(text)[0] + 16, 20)
        rect = _free_spot((x, y), size, taken, bounds)
        taken.append(rect)
        _chip(area, text, ALGORITHM_COLORS.get(algo, theme.GRAY), rect)


def draw_stand_in_city(surface, state):
    """Very simple map, used only if the Navigation map cannot be loaded."""
    city = state.city
    surface.fill(theme.PANEL)
    if not city:
        theme.draw_text(surface, "City map goes here", (420, 240),
                        color=theme.GRAY, center=True)
        return
    nodes, graph = city["nodes"], city["graph"]
    for a, roads in graph.items():
        for b, road in roads.items():
            pygame.draw.line(surface, theme.BORDER, nodes[a]["position"],
                             nodes[b]["position"], 8)
    for node in nodes.values():
        color = {"Restaurant": theme.RESTAURANT_COLOR,
                 "Customer": theme.CUSTOMER_COLOR}.get(node["type"], theme.GRAY)
        pygame.draw.circle(surface, color, node["position"], 8)
    for rider in state.riders:
        x, y = rider.position
        pygame.draw.circle(surface, theme.ORANGE, (int(x), int(y)), 12)