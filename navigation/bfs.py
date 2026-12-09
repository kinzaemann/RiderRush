
"""Breadth-First Search for Rider Rush's undirected road graph.

Public interface required by the team specification:
    bfs(graph, start, goal) -> dict

Run independently from the RiderRush project root:
    python -m navigation.bfs

Controls in the preview: Esc = exit.
"""

from collections import deque


BLUE = (56, 189, 248)  # Team PDF's BFS color: #38BDF8


def bfs(graph, start, goal):
    """Find a path with the fewest ROAD SEGMENTS (not least travel time).

    graph: city["graph"] in the shared project format.
    start/goal: node IDs such as "N01" or "N40".
    Returns the same five keys as DFS and A*, even if no route exists.
    """
    empty_result = {
        "found": False,
        "path": [],
        "nodes_explored": 0,
        "distance": None,
        "travel_time": None,
    }

    if start not in graph or goal not in graph:
        return empty_result

    queue = deque([start])
    visited = {start}
    parent = {start: None}
    nodes_explored = 0

    while queue:
        current = queue.popleft()
        nodes_explored += 1

        if current == goal:
            # Walk backwards from destination to starting point.
            path = []
            node = goal
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()

            total_distance = 0.0
            total_time = 0.0
            for first, second in zip(path, path[1:]):
                road = graph[first][second]
                total_distance += road["distance"]
                total_time += road["travel_time"]

            return {
                "found": True,
                "path": path,
                "nodes_explored": nodes_explored,
                "distance": total_distance,
                "travel_time": total_time,
            }

        # Sorted IDs give reproducible results when routes tie.
        for neighbor in sorted(graph[current]):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    empty_result["nodes_explored"] = nodes_explored
    return empty_result


def preview():
    """Draw a blue BFS route without modifying city_map.py or main.py."""
    import pygame
    from navigation.city_map import create_city, draw_city, draw_route

    pygame.init()
    city = create_city()
    start, goal = "N01", "N40"  # Burger House -> customer at N40
    result = bfs(city["graph"], start, goal)

    print("BFS route result:")
    print(result)

    screen = pygame.display.set_mode((840, 480))
    pygame.display.set_caption("Rider Rush | BFS Blue Route: N01 to N40")
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False

        draw_city(screen, city, riders=[])
        if result["found"]:
            draw_route(screen, city, result["path"], BLUE)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    preview()
