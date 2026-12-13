# Rider Rush - City Map
# Member 3: Navigation System

# This file will contain:
# 1. City locations and road intersections
# 2. Restaurants and customer locations
# 3. Road connections and travel costs
# 4. City map drawing functions

"""Rider Rush: 48-node fictional city (Member 3).

Coordinates are LOCAL to an 840 x 480 Pygame surface. The GUI member
places that surface at (20, 110) in the main window.

Public functions preserved from the team starter:
    create_city() -> {"nodes": ..., "graph": ...}
    draw_city(surface, city, riders) -> None
    draw_route(surface, city, path, color=...) -> None

Run preview from the RiderRush root folder:
    python -m navigation.city_map
"""

import pygame

MAP_WIDTH = 840
MAP_HEIGHT = 480
ROWS = 6
COLS = 8

# Keep these IDs fixed: the delivery and integration members will use them.
RESTAURANTS = {
    "N01": "Burger House",
    "N08": "Pizza Point",
    "N19": "Coffee Corner",
    "N25": "Taco Town",
    "N38": "Noodle Hub",
    "N44": "Wrap Station",
}
CUSTOMERS = {
    "N04": "City Mall", "N06": "Central Offices",
    "N11": "Green Apartments", "N15": "Maple Residence",
    "N21": "Sunset Villas", "N24": "Lake View",
    "N28": "North Hostel", "N31": "Tech Plaza",
    "N35": "Garden Homes", "N40": "South Campus",
    "N43": "Library Square", "N47": "West Apartments",
}

# Missing connections produce alternate routes and interesting dead ends.
# An item (a,b) represents one UNDIRECTED street that does not exist.
CLOSED_IN_LAYOUT = {
    (2, 3), (5, 6), (10, 11), (13, 14),
    (18, 19), (22, 23), (26, 27), (29, 30),
    (34, 35), (37, 38), (42, 43),
    (8, 16), (12, 20), (19, 27), (30, 38),
    (33, 41), (39, 47),
}

ROAD = (66, 78, 96)
ROAD_EDGE = (193, 205, 209)
BG = (166, 204, 178)
INTERSECTION = (51, 65, 83)
ORANGE = (251, 146, 60)
PURPLE = (129, 140, 248)
WHITE = (248, 250, 252)


def _node_id(number):
    return f"N{number:02d}"


def create_city():
    """Create an independent 48-node city with undirected weighted roads."""
    nodes = {}
    for row in range(ROWS):
        for col in range(COLS):
            number = row * COLS + col + 1
            node_id = _node_id(number)
            kind = "Intersection"
            name = f"Junction {number}"
            if node_id in RESTAURANTS:
                kind, name = "Restaurant", RESTAURANTS[node_id]
            elif node_id in CUSTOMERS:
                kind, name = "Customer", CUSTOMERS[node_id]
            # All locations fit comfortably inside 840 x 480.
            nodes[node_id] = {
                "position": (65 + col * 101, 45 + row * 77),
                "type": kind,
                "name": name,
            }

    graph = {node_id: {} for node_id in nodes}

    def add_road(first, second, distance, base_time):
        # Shorter road times: the whole 120-second shift remains playable.
        # Distance stays unchanged; A* and movement share these travel times.
        base_time = base_time / 4.0
        a, b = _node_id(first), _node_id(second)
        # Separate dict objects: traffic can update either direction.
        graph[a][b] = {"distance": distance, "base_time": base_time,
                       "travel_time": base_time}
        graph[b][a] = {"distance": distance, "base_time": base_time,
                       "travel_time": base_time}

    for row in range(ROWS):
        for col in range(COLS):
            number = row * COLS + col + 1
            if col + 1 < COLS:
                # Mixed travel times let A* respond to costs rather than just edges.
                distance = 5 + (row % 3)
                base_time = 3 + ((row + col) % 3)
                add_road(number, number + 1, distance, base_time)
            if row + 1 < ROWS:
                distance = 6 + (col % 3)
                base_time = 4 + ((row + 2 * col) % 3)
                add_road(number, number + COLS, distance, base_time)

    # Remove optional streets only when doing so keeps the WHOLE city connected.
    # This protects the delivery simulation from unreachable locations.
    def is_connected():
        seen = {"N01"}
        pending = ["N01"]
        while pending:
            here = pending.pop()
            for neighbor in graph[here]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    pending.append(neighbor)
        return len(seen) == len(nodes)

    for first, second in sorted(CLOSED_IN_LAYOUT):
        a, b = _node_id(first), _node_id(second)
        if b not in graph[a]:
            continue
        road_ab = graph[a].pop(b)
        road_ba = graph[b].pop(a)
        if not is_connected():
            graph[a][b] = road_ab
            graph[b][a] = road_ba

    return {"nodes": nodes, "graph": graph}


def _draw_blocks(surface):
    """Simple placeholder decorations; later we can polish them separately."""
    for row in range(ROWS - 1):
        for col in range(COLS - 1):
            x = 77 + col * 101
            y = 58 + row * 77
            area = pygame.Rect(x, y, 77, 50)
            if (row + col) % 5 == 0:
                pygame.draw.rect(surface, (112, 172, 126), area, border_radius=7)
                for dx, dy in ((20, 18), (55, 33)):
                    pygame.draw.circle(surface, (57, 124, 80), (x + dx, y + dy), 9)
            else:
                pygame.draw.rect(surface, (124, 158, 144), area.move(2, 3), border_radius=6)
                pygame.draw.rect(surface,
                                 (227, 209, 178) if (row + col) % 2 else (173, 195, 211),
                                 area, border_radius=6)
                pygame.draw.rect(surface, (175, 128, 111),
                                 pygame.Rect(x + 9, y + 10, 19, 26), border_radius=3)
                pygame.draw.rect(surface, (105, 145, 180),
                                 pygame.Rect(x + 43, y + 10, 23, 26), border_radius=3)


def draw_city(surface, city, riders):
    """Draw the map in LOCAL coordinates; do not modify the game state."""
    surface.fill(BG)
    nodes = city["nodes"]
    graph = city["graph"]
    _draw_blocks(surface)

    # Draw each undirected road once.
    for a, neighbors in graph.items():
        for b, road in neighbors.items():
            if a >= b:
                continue
            p1 = nodes[a]["position"]
            p2 = nodes[b]["position"]
            pygame.draw.line(surface, ROAD_EDGE, p1, p2, 19)
            pygame.draw.line(surface, ROAD, p1, p2, 15)
            pygame.draw.line(surface, (160, 171, 182), p1, p2, 1)

    font = pygame.font.SysFont("arial", 11, bold=True)
    mini = pygame.font.SysFont("arial", 10)
    for node_id, info in nodes.items():
        x, y = info["position"]
        kind = info["type"]
        color = ORANGE if kind == "Restaurant" else PURPLE if kind == "Customer" else INTERSECTION
        radius = 11 if kind != "Intersection" else 7
        pygame.draw.circle(surface, WHITE, (x, y), radius + 2)
        pygame.draw.circle(surface, color, (x, y), radius)
        if kind != "Intersection":
            label = font.render(node_id[1:], True, WHITE)
            surface.blit(label, label.get_rect(center=(x, y)))
        # All IDs can be inspected by holding N in the standalone preview;
        # this function deliberately avoids covering the map with 48 labels.

    for rider in riders:
        pos = getattr(rider, "position", None)
        if pos is None:
            continue
        px, py = round(pos[0]), round(pos[1])
        pygame.draw.circle(surface, (22, 163, 74), (px, py), 10)
        pygame.draw.circle(surface, WHITE, (px, py), 10, 2)
        label = font.render(str(getattr(rider, "rider_id", "R")), True, WHITE)
        surface.blit(label, label.get_rect(center=(px, py)))


def draw_route(surface, city, path, color=(34, 197, 94)):
    """Draw an already-calculated route; call after draw_city."""
    points = [city["nodes"][node_id]["position"] for node_id in path]
    if len(points) >= 2:
        pygame.draw.lines(surface, color, False, points, 5)
    for point in points:
        pygame.draw.circle(surface, color, point, 5)


def preview():
    """Run a standalone preview without changing shared main.py."""
    pygame.init()
    screen = pygame.display.set_mode((MAP_WIDTH, MAP_HEIGHT))
    pygame.display.set_caption("Rider Rush | 48-node City Preview")
    clock = pygame.time.Clock()
    city = create_city()
    font = pygame.font.SysFont("arial", 11, bold=True)
    running = True
    while running:
        show_ids = pygame.key.get_pressed()[pygame.K_n]
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
        draw_city(screen, city, riders=[])
        if show_ids:
            for node_id, info in city["nodes"].items():
                text = font.render(node_id[1:], True, (255, 255, 255))
                x, y = info["position"]
                bg = pygame.Rect(x - 10, y - 8, 20, 16)
                pygame.draw.rect(screen, (21, 39, 53), bg, border_radius=4)
                screen.blit(text, text.get_rect(center=(x, y)))
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    preview()

