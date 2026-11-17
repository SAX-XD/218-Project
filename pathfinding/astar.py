
import heapq
import math
from itertools import count

def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def astar(grid, start, goal, heuristic="manhattan", record_order=False):
    """Four-directional search on a valid rectangular 0/1 grid.

    Coordinates: (row, column). All moves cost 1.
    Nodes expanded includes the processed goal, matching Dijkstra.
    Runtime is measured externally by run_experiments.py.
    record_order is for UI playback; leave False for benchmarks.
    Grid shape and cell values must be validated before benchmarking.
    """
    if heuristic not in ("manhattan", "euclidean"):
        raise ValueError("Choose 'manhattan' or 'euclidean'")
    if not grid or not grid[0]:
        raise ValueError("Grid must be nonempty")
    rows, cols = len(grid), len(grid[0])
    start, goal = tuple(start), tuple(goal)
    for r, c in (start, goal):
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != 0:
            raise ValueError("Endpoints must be inside the grid and free")

    h = manhattan if heuristic == "manhattan" else euclidean
    serial = count()
  
    start_h = h(start, goal)
    frontier = [(start_h, start_h, next(serial), 0, start)]
    g_score = {start: 0}
    came_from = {}
    closed = set()
    expanded = 0
    order = []

    def result(path, cost):
        answer = {"path": path, "path_cost": cost,
                  "nodes_expanded": expanded}
        if record_order:
            answer["expanded_order"] = order
        return answer

    while frontier:
        _, _, _, current_g, current = heapq.heappop(frontier)
        if current in closed or current_g != g_score[current]:
            continue

        closed.add(current)
        expanded += 1
        if record_order:
            order.append(current)

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return result(path, float(current_g))

        r, c = current
        
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            neighbour = (r + dr, c + dc)
            nr, nc = neighbour
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] != 0 or neighbour in closed:
                continue
            tentative_g = current_g + 1
            if tentative_g < g_score.get(neighbour, math.inf):
                g_score[neighbour] = tentative_g
                came_from[neighbour] = current
                h_value = h(neighbour, goal)
                heapq.heappush(frontier, (tentative_g + h_value, h_value,
                                         next(serial), tentative_g, neighbour))

    return result([], math.inf)
