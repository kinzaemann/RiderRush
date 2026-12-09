
# Rider Rush - DFS Algorithm
# Member 3: Navigation

YELLOW = (234, 179, 8)


def dfs(graph, start, goal):
    """Find a route using Depth First Search."""

    # Result if no path is found
    empty_result = {
        "found": False,
        "path": [],
        "nodes_explored": 0,
        "distance": None,
        "travel_time": None
    }

    # Check if both locations exist
    if start not in graph or goal not in graph:
        return empty_result

    # Stack stores locations and their paths
    stack = [(start, [start])]
    visited = set()
    nodes_explored = 0

    while stack:

        # Take the last location from the stack
        current, path = stack.pop()

        if current in visited:
            continue

        visited.add(current)
        nodes_explored += 1

        # Check if destination is reached
        if current == goal:

            total_distance = 0
            total_time = 0

            # Calculate distance and travel time
            for i in range(len(path) - 1):
                first = path[i]
                second = path[i + 1]

                road = graph[first][second]

                total_distance += road["distance"]
                total_time += road["travel_time"]

            return {
                "found": True,
                "path": path,
                "nodes_explored": nodes_explored,
                "distance": float(total_distance),
                "travel_time": float(total_time)
            }

        # Explore neighboring locations
        for neighbor in sorted(graph[current], reverse=True):
            if neighbor not in visited:
                new_path = path + [neighbor]
                stack.append((neighbor, new_path))

    empty_result["nodes_explored"] = nodes_explored
    return empty_result


def preview():
    """Display the DFS route on our 48-node city."""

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

    result = dfs(city["graph"], start, goal)

    print("DFS Route Result:")
    print(result)

    screen = pygame.display.set_mode((840, 480))
    pygame.display.set_caption("Rider Rush - DFS Yellow Route")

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
                YELLOW
            )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    preview()
