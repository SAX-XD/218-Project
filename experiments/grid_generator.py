from __future__ import annotations

import random
from typing import Optional

Grid = list[list[int]]
Point = tuple[int, int]


def generate_grid(size: int, wall_density: float, seed: Optional[int] = None,
                  start: Point = (0, 0), goal: Optional[Point] = None) -> Grid:
    
    if size < 2:
        raise ValueError("size must be at least 2")
    if not 0 <= wall_density < 1:
        raise ValueError("wall_density must be in [0, 1)")
    goal = goal if goal is not None else (size - 1, size - 1)
    for row, col in (start, goal):
        if not (0 <= row < size and 0 <= col < size):
            raise ValueError("start/goal must be inside the grid")
    if start == goal:
        raise ValueError("start and goal must be different")

    rng = random.Random(seed)
    grid = [[0] * size for _ in range(size)]
    eligible = [(r, c) for r in range(size) for c in range(size)
                if (r, c) not in (start, goal)]
   
    n_walls = min(len(eligible), round(wall_density * size * size))
    for r, c in rng.sample(eligible, n_walls):
        grid[r][c] = 1
    return grid
