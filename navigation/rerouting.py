
# Rider Rush - Automatic Rerouting
# Member 3: Navigation

from navigation.route_finder import find_route



def reroute_at_intersection(rider, city):
    """Use A* to find a faster route at an intersection."""

    # Only A* uses traffic times to choose the fastest path.
    if getattr(rider, "algorithm", "A*") != "A*":
        return False

    path = rider.current_path

    if not path:
        return False

    # Never reroute in the middle of a road.
    if rider.edge_progress != 0:
        return False

    current = rider.current_node
    destination = path[-1]

    # Already at the destination
    if current == destination:
        return False

    graph = city["graph"]

    # Remaining part of the rider's existing route
    remaining_path = path[rider.path_index:]

    # Calculate its travel time using current traffic
    old_time = 0

    for start, end in zip(
        remaining_path,
        remaining_path[1:]
    ):
        old_time += graph[start][end]["travel_time"]

    # Calculate a new route with updated traffic
    result = find_route(
        city,
        current,
        destination,
        "A*"
    )

    if not result["found"]:
        return False

    new_time = result["travel_time"]

    # Only change routes if the new one is faster
    if (
        new_time < old_time - 0.000001
        and result["path"] != remaining_path
    ):

        rider.current_path = result["path"]
        rider.path_index = 0
        rider.edge_progress = 0.0
        rider.target_node = destination

        print(
            "Rerouted at", current,
            "| Old time:", round(old_time, 1),
            "| New time:", round(new_time, 1)
        )

        return True

    return False
