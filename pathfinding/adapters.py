"""Member 1 integration layer: one shared interface for every algorithm.

The three teammates' modules were written separately and speak slightly
different "languages":

    UI (Member 2)        grid = list of rows, 0 = open, 1 = wall
                         expects search(grid, start, goal) -> (visited_order, path)
    Dijkstra (Member 3)  takes a Grid object where WALL = -1 and any other
                         non-zero number is a terrain cost; returns SearchResult
    A* (Member 4)        takes the 0/1 list grid; returns a dict
    Experiments (M5)     0/1 list grid; expects a dict with
                         path, path_cost and nodes_expanded

This file translates between them so no teammate's algorithm had to be
rewritten. Everything else in the project imports the algorithms from here.

Shared conventions: coordinates are (row, column), movement is 4-directional,
every move costs 1, an unreachable goal gives path=[] and path_cost=math.inf,
and nodes_expanded counts every node taken off the queue and processed,
including the goal.
"""

from .astar import astar as _astar
from .dijkstra import dijkstra as _dijkstra
from .grid import Grid


class BinaryGrid(Grid):
    """Lets Member 3's Dijkstra read a 0/1 grid (0 = open, 1 = wall).

    Passing a 0/1 grid straight into Grid would be a silent bug: Grid treats
    1 as "terrain with cost 1", not as a wall, so Dijkstra would walk through
    every wall. This subclass reads the same list without copying it, so the
    benchmark timing is not inflated by a grid conversion.
    """

    def __init__(self, cells):
        self.cells = cells
        self.rows = len(cells)
        self.cols = len(cells[0]) if self.rows else 0
        self.diagonal = False

    def is_free(self, cell):
        return self.cells[cell[0]][cell[1]] == 0

    def terrain_cost(self, cell):
        return 1.0


def _check_grid(grid):
    if not grid or not grid[0]:
        raise ValueError("Grid must be nonempty")


# ---------------------------------------------------------------------------
# Dictionary interface: used by the experiments and the tests.
# Each returns {"path", "path_cost", "nodes_expanded", "expanded_order"}.
# ---------------------------------------------------------------------------

def run_dijkstra(grid, start, goal):
    _check_grid(grid)
    found = _dijkstra(BinaryGrid(grid), tuple(start), tuple(goal))
    return {"path": found.path, "path_cost": float(found.cost),
            "nodes_expanded": found.nodes_expanded,
            "expanded_order": found.visited_order}


def run_astar_manhattan(grid, start, goal):
    return _astar(grid, start, goal, heuristic="manhattan", record_order=True)


def run_astar_euclidean(grid, start, goal):
    return _astar(grid, start, goal, heuristic="euclidean", record_order=True)


ALGORITHMS = {
    "Dijkstra": run_dijkstra,
    "A* (Manhattan)": run_astar_manhattan,
    "A* (Euclidean)": run_astar_euclidean,
}


# ---------------------------------------------------------------------------
# UI interface: Member 2's GridUI wants (visited_order, path).
# ---------------------------------------------------------------------------

def as_ui_search(solve):
    """Wrap a dictionary-style algorithm as a GridUI search callback."""
    def search(grid, start, goal):
        answer = solve(grid, start, goal)
        return answer["expanded_order"], answer["path"]
    return search


UI_SEARCHES = {name: as_ui_search(solve) for name, solve in ALGORITHMS.items()}
