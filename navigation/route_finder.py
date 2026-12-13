
# Rider Rush - Route Finder
# Member 3: Navigation

from navigation.bfs import bfs
from navigation.dfs import dfs
from navigation.Astar import astar


def find_route(city, start, goal, algorithm):
    """Find a route using the selected algorithm."""

    graph = city["graph"]
    nodes = city["nodes"]

    if algorithm == "BFS":
        return bfs(graph, start, goal)

    elif algorithm == "DFS":
        return dfs(graph, start, goal)

    elif algorithm == "A*":
        return astar(graph, start, goal, nodes)

    else:
        raise ValueError("Unknown algorithm: " + str(algorithm))
