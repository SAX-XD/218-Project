
from pathfinding.adapters import run_dijkstra
from pathfinding.astar import astar as _astar


def dijkstra(grid, start, goal):
    return run_dijkstra(grid, start, goal)


def astar_manhattan(grid, start, goal):
    return _astar(grid, start, goal, heuristic="manhattan")


def astar_euclidean(grid, start, goal):
    return _astar(grid, start, goal, heuristic="euclidean")


ALGORITHM_SOURCE = "TEAM_IMPLEMENTATION"
ALGORITHMS = {
    "Dijkstra": dijkstra,
    "A* (Manhattan)": astar_manhattan,
    "A* (Euclidean)": astar_euclidean,
}
