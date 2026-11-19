# Tests for Member 3's Dijkstra, using BFS as an independent unit-cost oracle.

import math
import random
import unittest
from collections import deque

from pathfinding.dijkstra import dijkstra
from pathfinding.grid import Grid


def bfs_cost(rows, start, goal):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        (r, c), cost = queue.popleft()
        if (r, c) == goal:
            return cost
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if (0 <= nxt[0] < len(rows) and 0 <= nxt[1] < len(rows[0])
                    and rows[nxt[0]][nxt[1]] != "#" and nxt not in seen):
                seen.add(nxt)
                queue.append((nxt, cost + 1))
    return math.inf


class DijkstraTests(unittest.TestCase):
    def test_simple_detour(self):
        result = dijkstra(Grid.from_strings(["...", ".#.", "..."]), (0, 0), (2, 2))
        self.assertEqual(result.cost, 4)
        self.assertEqual((result.path[0], result.path[-1]), ((0, 0), (2, 2)))
        self.assertEqual(result.visited_order[-1], (2, 2))
        self.assertEqual(result.nodes_expanded, len(result.visited_order))

    def test_no_path(self):
        result = dijkstra(Grid.from_strings([".#.", ".#.", ".#."]), (0, 0), (2, 2))
        self.assertFalse(result.found)
        self.assertEqual(result.path, [])
        self.assertTrue(math.isinf(result.cost))

    def test_start_equals_goal(self):
        result = dijkstra(Grid.from_strings(["."]), (0, 0), (0, 0))
        self.assertEqual((result.path, result.cost, result.nodes_expanded),
                         ([(0, 0)], 0.0, 1))

    def test_weighted_terrain_is_avoided_when_cheaper(self):
        # Straight across the 9s costs 18; going around on open cells costs 5.
        result = dijkstra(Grid.from_strings([".99.", "...."]), (0, 0), (0, 3))
        self.assertEqual(result.cost, 5)
        self.assertNotIn((0, 1), result.path)

    def test_diagonal_moves(self):
        result = dijkstra(Grid.from_strings(["...", "...", "..."], diagonal=True),
                          (0, 0), (2, 2))
        self.assertAlmostEqual(result.cost, 2 * math.sqrt(2))

    def test_invalid_endpoints(self):
        grid = Grid.from_strings([".#"])
        with self.assertRaises(ValueError):
            dijkstra(grid, (0, 0), (0, 1))
        with self.assertRaises(ValueError):
            dijkstra(grid, (0, 0), (5, 5))

    def test_300_seeded_grids_match_bfs(self):
        rng = random.Random(218)
        for _ in range(300):
            n_rows, n_cols = rng.randint(2, 25), rng.randint(2, 25)
            density = rng.choice([0.1, 0.2, 0.3, 0.45])
            rows = [["#" if rng.random() < density else "." for _ in range(n_cols)]
                    for _ in range(n_rows)]
            rows[0][0] = rows[-1][-1] = "."
            goal = (n_rows - 1, n_cols - 1)
            result = dijkstra(Grid.from_strings(rows), (0, 0), goal)
            self.assertEqual(result.cost, bfs_cost(rows, (0, 0), goal))
            if result.found:
                self.assertEqual(len(result.path) - 1, result.cost)


if __name__ == "__main__":
    unittest.main(verbosity=2)
