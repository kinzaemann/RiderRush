
# Rider Rush - Automatic A* Rerouting
from navigation.route_finder import find_route


def reroute_at_intersection(rider, city):
    """At a node, replace the remaining A* route only when it saves time."""
    if getattr(rider, "algorithm", None) != "A*":
        return False
    if rider.edge_progress != 0 or not rider.current_path:
        return False

    current = rider.current_node
    destination = rider.current_path[-1]
    if current == destination:
        return False

    remaining = rider.current_path[rider.path_index:]
    graph = city["graph"]
    old_time = sum(graph[a][b]["travel_time"]
                   for a, b in zip(remaining, remaining[1:]))
    new = find_route(city, current, destination, "A*")

    if (new["found"] and new["path"] != remaining
            and new["travel_time"] < old_time - 1e-6):
        rider.current_path = new["path"]
        rider.path_index = 0
        rider.edge_progress = 0.0
        rider.target_node = destination
        print("Rerouted at", current, "| old:", round(old_time, 2),
              "| new:", round(new["travel_time"], 2))
        return True
    return False
