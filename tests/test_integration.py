# Member 1 integration tests: every algorithm, reached through the same
# adapters that main.py and run_experiments.py use, must agree.

import math
import unittest

import matplotlib
matplotlib.use("Agg")  # no window: lets the UI be built in a test

from experiments.algorithm_adapter import ALGORITHMS as BENCH_ALGORITHMS
from experiments.grid_generator import generate_grid
from experiments.reference_algorithms import dijkstra as reference_dijkstra
from pathfinding.adapters import ALGORITHMS, UI_SEARCHES
from pathfinding.grid_ui import GridUI
from run_experiments import validate_path


class IntegrationTests(unittest.TestCase):
    def test_all_algorithms_agree_on_generated_grids(self):
        seed = 0
        for size in (10, 20, 40):
            for density in (0.1, 0.2, 0.3, 0.4):
                for _ in range(15):
                    seed += 1
                    grid = generate_grid(size, density, seed)
                    start, goal = (0, 0), (size - 1, size - 1)
                    expected = reference_dijkstra(grid, start, goal)["path_cost"]
                    for group in (ALGORITHMS, BENCH_ALGORITHMS):
                        for name, solve in group.items():
                            result = solve(grid, start, goal)
                            solved = validate_path(grid, start, goal, result)
                            self.assertEqual(solved, not math.isinf(expected), name)
                            self.assertEqual(result["path_cost"], expected, name)

    def test_dijkstra_treats_1_as_a_wall(self):
        # Guards the 0/1 grid translation: the only route is around the wall.
        grid = [[0, 1, 0], [0, 1, 0], [0, 0, 0]]
        result = ALGORITHMS["Dijkstra"](grid, (0, 0), (0, 2))
        self.assertEqual(result["path_cost"], 6)
        self.assertTrue(all(grid[r][c] == 0 for r, c in result["path"]))

    def test_astar_never_expands_more_than_dijkstra(self):
        for seed in range(40):
            grid = generate_grid(30, 0.2, seed)
            counts = {name: solve(grid, (0, 0), (29, 29))["nodes_expanded"]
                      for name, solve in ALGORITHMS.items()}
            self.assertLessEqual(counts["A* (Manhattan)"], counts["Dijkstra"])
            self.assertLessEqual(counts["A* (Euclidean)"], counts["Dijkstra"])

    def test_ui_callbacks(self):
        grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        for name, search in UI_SEARCHES.items():
            visited, path = search(grid, (0, 0), (2, 2))
            self.assertEqual((path[0], path[-1]), ((0, 0), (2, 2)), name)
            self.assertEqual(len(path) - 1, 4, name)
            self.assertEqual(visited[-1], (2, 2), name)
            visited, path = search([[0, 1, 0]], (0, 0), (0, 2))
            self.assertEqual(path, [], name)

    def test_ui_runs_every_algorithm(self):
        ui = GridUI(UI_SEARCHES, rows=6, cols=8)
        ui.grid[1:5, 3] = 1  # a wall the path has to go around
        for name in UI_SEARCHES:
            ui._select_algorithm(name)
            ui._run_search(None)
            while ui.overlay.max() < 3:  # step the animation until PATH is drawn
                ui._advance_animation()
            self.assertIn("path found", ui.status.get_text())
            self.assertEqual(len(ui.path) - 1, 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
