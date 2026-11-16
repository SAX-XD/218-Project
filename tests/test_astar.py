# These standalone tests use BFS as an independent unit-cost oracle.
# The comparison with the team's Dijkstra is in tests/test_integration.py.

import math
import random
import unittest
from collections import deque
from pathfinding.astar import astar


def bfs_cost(grid, start, goal):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        point, cost = queue.popleft()
        if point == goal:
            return cost
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            r, c = point[0] + dr, point[1] + dc
            nxt = (r, c)
            if (0 <= r < len(grid) and 0 <= c < len(grid[0])
                    and grid[r][c] == 0 and nxt not in seen):
                seen.add(nxt)
                queue.append((nxt, cost + 1))
    return math.inf


class AStarTests(unittest.TestCase):
    def check_case(self, grid, start, goal):
        expected = bfs_cost(grid, start, goal)
        before = [row[:] for row in grid]
        for h in ('manhattan', 'euclidean'):
            for trace in (False, True):
                result = astar(grid, start, goal, h, trace)
                self.assertEqual(result['path_cost'], expected)
                self.assertEqual(grid, before)
                path = result['path']
                if math.isinf(expected):
                    self.assertEqual(path, [])
                else:
                    self.assertEqual((path[0], path[-1]), (start, goal))
                    self.assertEqual(len(path) - 1, expected)
                    self.assertTrue(all(grid[r][c] == 0 for r, c in path))
                    for a, b in zip(path, path[1:]):
                        self.assertEqual(abs(a[0]-b[0])+abs(a[1]-b[1]), 1)
                if trace:
                    order = result['expanded_order']
                    self.assertEqual(len(order), len(set(order)))
                    self.assertEqual(len(order), result['nodes_expanded'])
                    if path:
                        self.assertEqual(order[-1], goal)
                else:
                    self.assertNotIn('expanded_order', result)

    def test_450_seeded_grids(self):
        rng = random.Random(218)
        for _ in range(450):
            rows, cols = rng.randint(2, 25), rng.randint(2, 25)
            density = rng.choice([0.1, 0.2, 0.3, 0.45])
            grid = [[int(rng.random() < density) for _ in range(cols)]
                    for _ in range(rows)]
            grid[0][0] = grid[-1][-1] = 0
            self.check_case(grid, (0, 0), (rows-1, cols-1))

    def test_edge_cases(self):
        self.check_case([[0]], (0, 0), (0, 0))
        self.assertEqual(astar([[0]], (0, 0), (0, 0))['nodes_expanded'], 1)
        self.check_case([[0, 1, 0]], (0, 0), (0, 2))
        self.check_case([[0,1,0],[0,1,0],[0,0,0]], (0,0), (0,2))
        self.check_case([[0]*5 for _ in range(3)], (0,0), (2,4))

    def test_input_guards(self):
        for grid, start, goal in [([], (0,0), (0,0)),
                                  ([[1,0]], (0,0), (0,1)),
                                  ([[0]], (-1,0), (0,0))]:
            with self.assertRaises(ValueError):
                astar(grid, start, goal)
        with self.assertRaises(ValueError):
            astar([[0]], (0,0), (0,0), 'invalid')


if __name__ == '__main__':
    unittest.main(verbosity=2)
