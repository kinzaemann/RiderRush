from navigation.route_finder import find_route


def reroute_at_intersection(rider, city):

    if rider.algorithm != "A*":
        return False

    if rider.edge_progress != 0 or not rider.current_path:
        return False

    destination = rider.current_path[-1]

    if rider.current_node == destination:
        return False

    result = find_route(
        city, rider.current_node, destination, "A*"
    )

    if result["found"]:
        rider.current_path = result["path"]
        rider.path_index = 0
        rider.target_node = destination
        return True

    return False
