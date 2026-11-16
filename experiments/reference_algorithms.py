"""Correctness-checked reference algorithms used UNTIL teammate code is plugged in.

Movement: 4-directional, uniform edge cost 1, Manhattan heuristic for A*.
These implementations are not a substitute for evaluating the actual group's code.
"""
from __future__ import annotations

import heapq
import itertools
import math
from .grid_generator import Grid, Point


def neighbors(grid: Grid, pos: Point):
    r, c = pos
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == 0:
            yield (nr, nc)


def _shortest_path(grid: Grid, start: Point, goal: Point, use_heuristic: bool) -> dict:
    heuristic = (lambda pos: abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])) if use_heuristic else (lambda pos: 0)
    tie = itertools.count()
    frontier = [(heuristic(start), next(tie), 0, start)]
    best_g = {start: 0}
    parents: dict[Point, Point] = {}
    closed: set[Point] = set()
    expanded = 0

    while frontier:
        _, _, g, current = heapq.heappop(frontier)
        if g != best_g.get(current) or current in closed:
            continue
        closed.add(current)
        expanded += 1  # Count a valid node popped/expanded, including the goal
        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(parents[path[-1]])
            path.reverse()
            return {"path": path, "path_cost": float(g), "nodes_expanded": expanded}
        for nxt in neighbors(grid, current):
            new_g = g + 1
            if new_g < best_g.get(nxt, math.inf):
                best_g[nxt] = new_g
                parents[nxt] = current
                heapq.heappush(frontier, (new_g + heuristic(nxt), next(tie), new_g, nxt))
    return {"path": [], "path_cost": math.inf, "nodes_expanded": expanded}


def dijkstra(grid: Grid, start: Point, goal: Point) -> dict:
    """Return {path, path_cost, nodes_expanded}."""
    return _shortest_path(grid, start, goal, use_heuristic=False)


def astar(grid: Grid, start: Point, goal: Point) -> dict:
    """Return {path, path_cost, nodes_expanded}."""
    return _shortest_path(grid, start, goal, use_heuristic=True)
