"""Integration point between the team's algorithms and the experiment runner.

Every function accepts (grid, start, goal) and returns a dictionary with:
  'path': list of (row, column) locations, empty if no route
  'path_cost': float (math.inf if no route)
  'nodes_expanded': integer (nodes actually processed by the search)

The benchmark versions below do not record the A* expansion order, so the
timing measures the search itself. Dijkstra (Member 3) always records its
visited order internally; that is part of its implementation and is included
in its time. This module never imports the UI, so experiments run headless.
"""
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
