
# Rider Rush - Dynamic Traffic
# Traffic changes every 15 game seconds
TRAFFIC_INTERVAL = 15

# Travel time multipliers
MULTIPLIERS = {
    "Low": 1.0,
    "Medium": 1.5,
    "High": 2.0
}


def update_traffic(city, elapsed_time, difficulty="Medium"):
    """Update road travel times according to traffic."""

    graph = city["graph"]

    # Determine the current traffic period
    period = int(elapsed_time // TRAFFIC_INTERVAL)

    # Check each road in the city
    for start in graph:
        for end in graph[start]:

            # Update each two-way road only once
            if start >= end:
                continue

            road = graph[start][end]

            # Use node numbers to create predictable traffic
            start_number = int(start[1:])
            end_number = int(end[1:])

            value = (
                start_number * 7
                + end_number * 3
                + period * 5
            ) % 9

            limits = {
                "Easy": (7, 8),
                "Medium": (5, 7),
                "Hard": (3, 5)
            }

            low_limit, medium_limit = limits[difficulty]

            if value < low_limit:
                level = "Low"
            elif value < medium_limit:
                level = "Medium"
            else:
                level = "High"

            # Calculate new travel time
            base_time = road["base_time"]
            new_time = base_time * MULTIPLIERS[level]

            # Update both directions
            graph[start][end]["travel_time"] = new_time
            graph[end][start]["travel_time"] = new_time


def test_traffic():
    """Test traffic using our 48-node city."""

    from navigation.city_map import create_city
    from navigation.astar import astar

    city = create_city()

    # Calculate original A* route
    original = astar(
        city["graph"], "N01", "N40", city["nodes"]
    )

    print("Before traffic:")
    print("Travel time:", original["travel_time"])
    print("Path:", original["path"])

    # Update traffic after 30 seconds
    update_traffic(city, 30)

    # Calculate A* again using updated road costs
    updated = astar(
        city["graph"], "N01", "N40", city["nodes"]
    )

    print("\nAfter traffic:")
    print("Travel time:", updated["travel_time"])
    print("Path:", updated["path"])

    # Check that both directions have the same travel time
    for start in city["graph"]:
        for end in city["graph"][start]:
            assert (
                city["graph"][start][end]["travel_time"]
                == city["graph"][end][start]["travel_time"]
            )

    print("\nTraffic test passed!")


if __name__ == "__main__":
    test_traffic()
