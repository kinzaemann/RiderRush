
# Rider Rush - A* Search Algorithm

import heapq
import math

GREEN = (34, 197, 94)


def astar(graph, start, goal, nodes):
    """Find the fastest route using A* Search."""

    no_route = {
        "found": False,
        "path": [],
        "nodes_explored": 0,
        "distance": None,
        "travel_time": None
    }

    # Check if the starting point and destination exist
    if start not in graph or goal not in graph:
        return no_route

    if start not in nodes or goal not in nodes:
        return no_route

    # Find the smallest travel time per pixel of road
    ratios = []

    for first in graph:
        for second, road in graph[first].items():

            length = math.dist(
                nodes[first]["position"],
                nodes[second]["position"]
            )

            if length > 0:
                ratios.append(road["travel_time"] / length)

    minimum_ratio = min(ratios, default=0)

    # Estimate remaining travel time
    def heuristic(node):
        distance = math.dist(
            nodes[node]["position"],
            nodes[goal]["position"]
        )

        return distance * minimum_ratio

    # Priority queue: estimated cost, current cost, node
    queue = [(heuristic(start), 0.0, start)]

    best_time = {start: 0.0}
    parent = {start: None}
    explored = set()

    while queue:

        # Explore the node with the lowest estimated cost
        _, current_time, current = heapq.heappop(queue)

        if current in explored:
            continue

        explored.add(current)

        # Destination reached
        if current == goal:

            path = []
            node = goal

            # Reconstruct the route
            while node is not None:
                path.append(node)
                node = parent[node]

            path.reverse()

            # Calculate total road distance
            total_distance = 0.0

            for first, second in zip(path, path[1:]):
                total_distance += graph[first][second]["distance"]

            return {
                "found": True,
                "path": path,
                "nodes_explored": len(explored),
                "distance": total_distance,
                "travel_time": current_time
            }

        # Explore connected roads
        for neighbor in sorted(graph[current]):

            road = graph[current][neighbor]

            new_time = current_time + road["travel_time"]

            # Update if we found a faster way
            if new_time < best_time.get(neighbor, float("inf")):

                best_time[neighbor] = new_time
                parent[neighbor] = current

                estimated_total = new_time + heuristic(neighbor)

                heapq.heappush(
                    queue,
                    (estimated_total, new_time, neighbor)
                )

    no_route["nodes_explored"] = len(explored)
    return no_route


def preview():
    """Display the A* route on our 48-node city."""

    import pygame

    from navigation.city_map import (
        create_city,
        draw_city,
        draw_route
    )

    pygame.init()

    city = create_city()

    start = "N01"
    goal = "N40"

    result = astar(
        city["graph"],
        start,
        goal,
        city["nodes"]
    )

    print("A* Route Result:")
    print(result)

    screen = pygame.display.set_mode((840, 480))

    pygame.display.set_caption(
        "Rider Rush - A* Green Route"
    )

    clock = pygame.time.Clock()
    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        draw_city(screen, city, riders=[])

        if result["found"]:
            draw_route(
                screen,
                city,
                result["path"],
                GREEN
            )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    preview()
