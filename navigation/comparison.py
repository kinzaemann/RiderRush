
# Rider Rush - Interactive Route Comparison
import pygame

from navigation.city_map import create_city, draw_city, draw_route
from navigation.route_finder import find_route


# Window settings
WIDTH = 1100
HEIGHT = 560

MAP_X = 15
MAP_Y = 55

COLORS = {
    "BFS": (56, 189, 248),
    "DFS": (234, 179, 8),
    "A*": (34, 197, 94)
}

WHITE = (248, 250, 252)
GRAY = (148, 163, 184)


def get_clicked_node(city, mouse_position):
    """Find the city node clicked by the player."""

    # Convert screen position to map position
    mouse_x = mouse_position[0] - MAP_X
    mouse_y = mouse_position[1] - MAP_Y

    for node_id, info in city["nodes"].items():

        node_x, node_y = info["position"]

        distance = (
            (mouse_x - node_x) ** 2
            + (mouse_y - node_y) ** 2
        )

        # Allow clicking within 18 pixels of a node
        if distance <= 18 ** 2:
            return node_id

    return None


def calculate_routes(city, start, goal):
    """Calculate BFS, DFS and A* for the same journey."""

    results = {}

    for algorithm in ["BFS", "DFS", "A*"]:
        results[algorithm] = find_route(
            city, start, goal, algorithm
        )

    return results


def main():

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rider Rush - Route Comparison")

    font = pygame.font.SysFont("arial", 20, bold=True)
    small_font = pygame.font.SysFont("arial", 16)
    clock = pygame.time.Clock()

    city = create_city()

    # The user will select these by clicking
    start = None
    goal = None

    selected = "BFS"
    results = {}

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_1:
                    selected = "BFS"

                elif event.key == pygame.K_2:
                    selected = "DFS"

                elif event.key == pygame.K_3:
                    selected = "A*"

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    clicked = get_clicked_node(
                        city, event.pos
                    )

                    if clicked is not None:

                        # First click selects the start
                        if start is None or goal is not None:
                            start = clicked
                            goal = None
                            results = {}

                        # Second click selects the destination
                        else:
                            goal = clicked

                            results = calculate_routes(
                                city, start, goal
                            )

        # Draw background
        screen.fill((15, 23, 42))

        # Draw map
        map_surface = pygame.Surface((840, 480))

        draw_city(map_surface, city, riders=[])

        # Draw calculated route
        if start is not None and goal is not None:

            result = results[selected]

            if result["found"]:
                draw_route(
                    map_surface,
                    city,
                    result["path"],
                    COLORS[selected]
                )

        # Highlight starting node
        if start is not None:
            position = city["nodes"][start]["position"]
            pygame.draw.circle(
                map_surface, (255, 255, 255),
                position, 16, 3
            )

        # Highlight destination
        if goal is not None:
            position = city["nodes"][goal]["position"]
            pygame.draw.circle(
                map_surface, (239, 68, 68),
                position, 17, 3
            )

        screen.blit(map_surface, (MAP_X, MAP_Y))

        # Heading
        heading = font.render(
            "RIDER RUSH - ROUTE COMPARISON",
            True, WHITE
        )
        screen.blit(heading, (20, 15))

        # Information panel
        x = 875

        lines = [
            "ROUTE CONTROL",
            "",
            "1 = BFS",
            "2 = DFS",
            "3 = A*",
            "",
            "Start: " + str(start or "Select node"),
            "Goal: " + str(goal or "Select node"),
            "",
            "Algorithm: " + selected
        ]

        y = 65

        for line in lines:
            text = small_font.render(line, True, WHITE)
            screen.blit(text, (x, y))
            y += 27

        # Show selected route statistics
        if goal is not None:

            result = results[selected]

            if result["found"]:

                info = [
                    "Route found: Yes",
                    "Segments: " + str(len(result["path"]) - 1),
                    "Distance: " + str(round(result["distance"], 1)),
                    "Time: " + str(round(result["travel_time"], 1)),
                    "Explored: " + str(result["nodes_explored"])
                ]

            else:
                info = ["No route found"]

            y = 360

            for line in info:

                text = small_font.render(
                    line, True, COLORS[selected]
                )

                screen.blit(text, (x, y))
                y += 29

        else:
            message = "Click two map nodes"
            text = small_font.render(message, True, GRAY)
            screen.blit(text, (x, 365))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
