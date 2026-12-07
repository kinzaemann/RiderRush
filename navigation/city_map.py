# Rider Rush - City Map
# Member 3: Navigation System

# This file will contain:
# 1. City locations and road intersections
# 2. Restaurants and customer locations
# 3. Road connections and travel costs
# 4. City map drawing functions

"""Rider Rush city graph and map renderer (Member 3).

Coordinates are LOCAL to the 840 x 480 map panel, not the full game window.
"""

import pygame

MAP_WIDTH = 840
MAP_HEIGHT = 480

# Shared specification: each node has position, type and name.
RESTAURANTS = {"N01": "Burger House", "N04": "Pizza Point", "N09": "Coffee Corner"}
CUSTOMERS = {"N07": "City Mall", "N12": "Green Apartments", "N16": "Sunset Villas"}

ROAD = (74, 89, 108)
ROAD_EDGE = (185, 198, 206)
BG = (169, 204, 175)
INTERSECTION = (54, 66, 82)
ORANGE = (251, 146, 60)
PURPLE = (129, 140, 248)
WHITE = (248, 250, 252)


def create_city():
    """Return independent node and undirected road dictionaries."""
    nodes = {}
    for row in range(4):
        for col in range(4):
            index = row * 4 + col + 1
            node_id = f"N{index:02d}"
            kind = "Intersection"
            name = f"Junction {index}"
            if node_id in RESTAURANTS:
                kind, name = "Restaurant", RESTAURANTS[node_id]
            elif node_id in CUSTOMERS:
                kind, name = "Customer", CUSTOMERS[node_id]
            nodes[node_id] = {
                "position": (100 + col * 200, 70 + row * 110),
                "type": kind,
                "name": name,
            }

    graph = {node_id: {} for node_id in nodes}

    def add_road(a, b, distance, base_time):
        # Separate dictionaries are essential: traffic may change each direction.
        graph[a][b] = {"distance": distance, "base_time": base_time,
                       "travel_time": base_time}
        graph[b][a] = {"distance": distance, "base_time": base_time,
                       "travel_time": base_time}

    for row in range(4):
        for col in range(4):
            i = row * 4 + col + 1
            here = f"N{i:02d}"
            if col < 3:
                add_road(here, f"N{i + 1:02d}", distance=5, base_time=3)
            if row < 3:
                add_road(here, f"N{i + 4:02d}", distance=6, base_time=4)
    return {"nodes": nodes, "graph": graph}


def draw_city(surface, city, riders):
    """Draw city on an 840x480 LOCAL map surface; return nothing.

    Caller can blit this surface at (20, 110) in the 1280x720 game window.
    """
    surface.fill(BG)
    nodes = city["nodes"]
    graph = city["graph"]

    # Decorative city blocks sit between the roads (never on a road).
    for row in range(3):
        for col in range(3):
            left = 124 + col * 200
            top = 88 + row * 110
            block = pygame.Rect(left, top, 151, 75)
            pygame.draw.rect(surface, (132, 173, 142), block.move(3, 4), border_radius=10)
            pygame.draw.rect(surface, (226, 216, 187) if (row + col) % 3 else (115, 160, 124),
                             block, border_radius=10)
            if (row + col) % 3:
                pygame.draw.rect(surface, (189, 130, 105),
                                 pygame.Rect(left + 16, top + 13, 48, 45), border_radius=5)
                pygame.draw.rect(surface, (119, 151, 182),
                                 pygame.Rect(left + 86, top + 15, 47, 40), border_radius=5)
            else:
                for dx, dy in [(38, 30), (92, 45), (124, 24)]:
                    pygame.draw.circle(surface, (56, 131, 85), (left + dx, top + dy), 12)

    # Road drawing: each undirected edge is drawn once.
    for a, neighbors in graph.items():
        for b in neighbors:
            if a >= b:
                continue
            p1 = nodes[a]["position"]
            p2 = nodes[b]["position"]
            pygame.draw.line(surface, ROAD_EDGE, p1, p2, 37)
            pygame.draw.line(surface, ROAD, p1, p2, 31)
            pygame.draw.line(surface, (131, 147, 164), p1, p2, 2)

    # Important map markers and readable IDs.
    font = pygame.font.SysFont("arial", 13, bold=True)
    small = pygame.font.SysFont("arial", 11)
    for node_id, details in nodes.items():
        x, y = details["position"]
        kind = details["type"]
        color = ORANGE if kind == "Restaurant" else PURPLE if kind == "Customer" else INTERSECTION
        radius = 15 if kind != "Intersection" else 8
        pygame.draw.circle(surface, (255, 255, 255), (x, y), radius + 3)
        pygame.draw.circle(surface, color, (x, y), radius)
        label = font.render(node_id[1:], True, WHITE)
        surface.blit(label, label.get_rect(center=(x, y)))
        if kind != "Intersection":
            text = small.render(details["name"], True, (20, 38, 45))
            box = text.get_rect(midtop=(x, y + 20))
            # Keep labels within the local map area.
            box.clamp_ip(surface.get_rect())
            pygame.draw.rect(surface, (241, 245, 249), box.inflate(8, 5), border_radius=4)
            surface.blit(text, box)

    # Rider rendering supports the shared Rider.position tuple.
    for rider in riders:
        pos = getattr(rider, "position", None)
        if pos is None:
            continue
        x, y = round(pos[0]), round(pos[1])
        pygame.draw.circle(surface, (22, 163, 74), (x, y), 12)
        pygame.draw.circle(surface, WHITE, (x, y), 12, 2)
        rid = str(getattr(rider, "rider_id", "R"))
        label = font.render(rid, True, WHITE)
        surface.blit(label, label.get_rect(center=(x, y)))


def draw_route(surface, city, path, color=(34, 197, 94)):
    """Optional overlay: call after draw_city to highlight a calculated route."""
    points = [city["nodes"][node_id]["position"] for node_id in path]
    if len(points) >= 2:
        pygame.draw.lines(surface, color, False, points, 7)
    for point in points:
        pygame.draw.circle(surface, color, point, 6)


def preview():
    """Standalone map preview; doesn't change the shared game main.py."""
    pygame.init()
    screen = pygame.display.set_mode((MAP_WIDTH, MAP_HEIGHT))
    pygame.display.set_caption("Rider Rush | Member 3 City Preview")
    clock = pygame.time.Clock()
    city = create_city()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        draw_city(screen, city, riders=[])
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    preview()
