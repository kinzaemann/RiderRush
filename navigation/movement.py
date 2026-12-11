
# Rider Rush - Dynamic Rider Movement
# Member 3: Navigation

import pygame

from navigation.city_map import create_city, draw_city, draw_route
from navigation.route_finder import find_route
from navigation.traffic import update_traffic
from navigation.rerouting import reroute_at_intersection


# Window settings
MAP_X = 15
MAP_Y = 55

# Algorithm route colors
COLORS = {
    "BFS": (56, 189, 248),
    "DFS": (234, 179, 8),
    "A*": (34, 197, 94)
}


def update_movement(rider, city, dt):
    """Move a rider along the assigned route."""

    if dt <= 0 or not rider.current_path:
        return

    graph = city["graph"]
    nodes = city["nodes"]

    remaining_time = dt

    while remaining_time > 0:

        # Read the current path again because rerouting
        # may change it at an intersection.
        path = rider.current_path

        # Check if the journey is complete
        if rider.path_index >= len(path) - 1:

            rider.current_node = path[-1]
            rider.position = nodes[path[-1]]["position"]
            rider.edge_progress = 0.0

            rider.target_node = None
            rider.status = "Idle"
            rider.available = True
            return

        # Identify the current road
        start = path[rider.path_index]
        end = path[rider.path_index + 1]

        road = graph[start][end]

        # Traffic affects road travel time
        road_time = max(0.001, road["travel_time"])

        # Calculate how much time this road needs
        time_needed = (
            (1.0 - rider.edge_progress) * road_time
        )

        time_used = min(remaining_time, time_needed)

        old_progress = rider.edge_progress

        rider.edge_progress += time_used / road_time
        remaining_time -= time_used

        # Add the distance travelled
        progress_added = (
            rider.edge_progress - old_progress
        )

        rider.distance_travelled += (
            road["distance"] * progress_added
        )

        # Calculate smooth rider position
        x1, y1 = nodes[start]["position"]
        x2, y2 = nodes[end]["position"]

        progress = rider.edge_progress

        x = x1 + (x2 - x1) * progress
        y = y1 + (y2 - y1) * progress

        rider.position = (x, y)
        rider.target_node = end
        rider.status = "Moving"
        rider.available = False

        # Rider reaches the next intersection
        if rider.edge_progress >= 1.0 - 0.000001:

            rider.current_node = end
            rider.path_index += 1
            rider.edge_progress = 0.0
            rider.position = nodes[end]["position"]

            # NEW: Check for a better A* route
            # using the updated traffic.
            reroute_at_intersection(rider, city)

    # Check arrival after using the available time
    path = rider.current_path

    if rider.path_index >= len(path) - 1:

        rider.current_node = path[-1]
        rider.position = nodes[path[-1]]["position"]

        rider.edge_progress = 0.0
        rider.target_node = None
        rider.status = "Idle"
        rider.available = True


class TestRider:
    """Simple test rider for the movement preview."""

    def __init__(self, city, start):

        self.rider_id = "R1"

        self.current_node = start
        self.position = city["nodes"][start]["position"]

        self.current_path = []
        self.path_index = 0
        self.edge_progress = 0.0

        self.target_node = None
        self.distance_travelled = 0.0

        self.algorithm = "A*"

        self.status = "Idle"
        self.available = True


def get_clicked_node(city, mouse_position):
    """Find which city node was clicked."""

    # Convert screen coordinates into map coordinates
    mouse_x = mouse_position[0] - MAP_X
    mouse_y = mouse_position[1] - MAP_Y

    for node_id, info in city["nodes"].items():

        x, y = info["position"]

        distance_squared = (
            (mouse_x - x) ** 2
            + (mouse_y - y) ** 2
        )

        # Accept clicks within 18 pixels
        if distance_squared <= 18 ** 2:
            return node_id

    return None


def assign_route(rider, city, destination, algorithm):
    """Calculate and assign the rider's new route."""

    start = rider.current_node

    result = find_route(
        city,
        start,
        destination,
        algorithm
    )

    if result["found"]:

        # Remember the selected algorithm
        rider.algorithm = algorithm

        # Assign the new route
        rider.current_path = result["path"]
        rider.path_index = 0
        rider.edge_progress = 0.0

        rider.position = city["nodes"][start]["position"]

        if start == destination:
            rider.target_node = None
            rider.status = "Idle"
            rider.available = True

        else:
            rider.target_node = destination
            rider.status = "Moving"
            rider.available = False

    return result


def preview():
    """Open the interactive movement test window."""

    pygame.init()

    screen = pygame.display.set_mode((1100, 560))

    pygame.display.set_caption(
        "Rider Rush - Dynamic Movement and Rerouting"
    )

    font = pygame.font.SysFont("arial", 20, bold=True)
    small_font = pygame.font.SysFont("arial", 16)

    clock = pygame.time.Clock()

    # Create city and test rider
    city = create_city()
    rider = TestRider(city, "N01")

    algorithm = "A*"
    route_color = COLORS[algorithm]

    destination = None
    result = None

    game_time = 0.0
    paused = False

    update_traffic(city, game_time)

    running = True

    while running:

        # Time since previous frame
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                # Close the window
                if event.key == pygame.K_ESCAPE:
                    running = False

                # Pause / resume
                elif event.key == pygame.K_SPACE:
                    paused = not paused

                # Select BFS
                elif event.key == pygame.K_1:
                    algorithm = "BFS"

                # Select DFS
                elif event.key == pygame.K_2:
                    algorithm = "DFS"

                # Select A*
                elif event.key == pygame.K_3:
                    algorithm = "A*"

                # Restart the preview
                elif event.key == pygame.K_r:

                    city = create_city()
                    rider = TestRider(city, "N01")

                    destination = None
                    result = None

                    game_time = 0.0
                    paused = False

                    route_color = COLORS[algorithm]

                    update_traffic(city, game_time)

            elif event.type == pygame.MOUSEBUTTONDOWN:

                # Left-click while the game is running
                if event.button == 1 and not paused:

                    clicked = get_clicked_node(
                        city,
                        event.pos
                    )

                    # Select a destination only when idle
                    if clicked is not None and rider.available:

                        destination = clicked

                        result = assign_route(
                            rider,
                            city,
                            destination,
                            algorithm
                        )

                        # Remember route color
                        route_color = COLORS[algorithm]

        # Update simulation
        if not paused:

            # Preview runs 3 times faster
            game_dt = dt * 3

            game_time += game_dt

            # Update changing traffic
            update_traffic(city, game_time)

            # Move rider and check for rerouting
            update_movement(
                rider,
                city,
                game_dt
            )

        # Draw background
        screen.fill((15, 23, 42))

        # Draw the 48-node city
        map_surface = pygame.Surface((840, 480))

        draw_city(
            map_surface,
            city,
            riders=[]
        )

        # Draw CURRENT path, not the old result.
        # This updates visually when rerouting happens.
        if rider.current_path:

            draw_route(
                map_surface,
                city,
                rider.current_path,
                route_color
            )

        # Highlight chosen destination
        if destination is not None:

            goal_position = city["nodes"][
                destination
            ]["position"]

            pygame.draw.circle(
                map_surface,
                (255, 255, 255),
                goal_position,
                17,
                3
            )

        # Draw red moving rider
        px, py = rider.position

        pygame.draw.circle(
            map_surface,
            (239, 68, 68),
            (round(px), round(py)),
            12
        )

        pygame.draw.circle(
            map_surface,
            (255, 255, 255),
            (round(px), round(py)),
            12,
            2
        )

        screen.blit(
            map_surface,
            (MAP_X, MAP_Y)
        )

        # Window heading
        title = font.render(
            "RIDER RUSH - MOVEMENT AND REROUTING",
            True,
            (255, 255, 255)
        )

        screen.blit(title, (20, 15))

        # Display rider information
        lines = [
            "RIDER R1",
            "",
            "Click a destination",
            "when rider is idle",
            "",
            "1 = BFS",
            "2 = DFS",
            "3 = A*",
            "",
            "Selected: " + algorithm,
            "Node: " + rider.current_node,
            "Goal: " + str(destination or "None"),
            "Status: " + rider.status,
            "",
            "Distance: " + str(
                round(rider.distance_travelled, 1)
            ),
            "Time: " + str(
                round(game_time, 1)
            ),
            "",
            "SPACE: Pause",
            "R: Restart",
            "ESC: Exit"
        ]

        if paused:
            lines.append("PAUSED")

        y = 45

        for line in lines:

            message = small_font.render(
                line,
                True,
                (248, 250, 252)
            )

            screen.blit(message, (875, y))
            y += 24

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    preview()
