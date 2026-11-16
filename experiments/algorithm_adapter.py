"""Integration point: replace imports below with your teammates' actual algorithms.

Both functions must accept (grid, start, goal) and return a dictionary with:
  'path': list of (row, column) locations, empty if no route
  'path_cost': float (math.inf if no route)
  'nodes_expanded': integer (nodes actually processed by the search)

If teammates return different data, wrap/adapt their result here. Avoid importing
Pygame or the GUI app in this module; experiments must run without a window.
"""
from .reference_algorithms import dijkstra, astar  # TODO: replace with team code

ALGORITHM_SOURCE = "REFERENCE_ONLY_NOT_TEAM_CODE"
ALGORITHMS = {"Dijkstra": dijkstra, "A*": astar}
