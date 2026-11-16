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

    def test_ui_zoom_and_pan_stay_inside_the_grid(self):
        from matplotlib.backend_bases import KeyEvent, MouseEvent
        ui = GridUI(UI_SEARCHES, rows=12, cols=18)
        canvas = ui.figure.canvas
        canvas.draw()

        def mouse(name, cell, **extra):
            x, y = ui.axes.transData.transform((cell[1], cell[0]))
            canvas.callbacks.process(name, MouseEvent(name, canvas, x, y, **extra))

        def check_view():
            x0, x1, y0, y1 = ui.view
            self.assertGreaterEqual(x0, -0.5)
            self.assertLessEqual(x1, 17.5 + 1e-9)
            self.assertGreaterEqual(y0, -0.5)
            self.assertLessEqual(y1, 11.5 + 1e-9)
            # Cells stay square: the view keeps the grid's 18:12 shape.
            self.assertAlmostEqual((x1 - x0) / (y1 - y0), 18 / 12)
            self.assertEqual(ui.axes.get_xlim(), (x0, x1))
            self.assertEqual(ui.axes.get_ylim(), (y1, y0))

        for _ in range(30):                       # zoom in far past the limit
            mouse("scroll_event", (9, 14), step=1)
            check_view()
        self.assertAlmostEqual(ui.view[3] - ui.view[2], 3)
        self.assertTrue(ui.view[0] < 14 < ui.view[1])   # cursor cell still shown

        # Drawing still hits the right cell while zoomed in.
        mouse("button_press_event", (9, 14), button=1)
        mouse("button_release_event", (9, 14), button=1)
        self.assertEqual(ui.grid[9, 14], 1)

        # Middle-drag pans without drawing; arrow keys pan; never off the grid.
        walls = int(ui.grid.sum())
        mouse("button_press_event", (9, 14), button=2)
        mouse("motion_notify_event", (0, 0), button=2)
        mouse("button_release_event", (0, 0), button=2)
        check_view()
        for key in ["left"] * 40 + ["up"] * 40 + ["right"] * 40 + ["down"] * 40:
            canvas.callbacks.process("key_press_event", KeyEvent("key_press_event", canvas, key))
            check_view()
        self.assertEqual(int(ui.grid.sum()), walls)

        for _ in range(30):                       # zoom out stops at the full grid
            mouse("scroll_event", (9, 14), step=-1)
        self.assertEqual(ui.view, ui.full_view)
        mouse("scroll_event", (5, 5), step=3)
        ui._reset_view()
        self.assertEqual(ui.view, ui.full_view)


if __name__ == "__main__":
    unittest.main(verbosity=2)
