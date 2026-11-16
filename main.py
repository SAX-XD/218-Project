"""CSCI218 Topic 8: Intelligent Pathfinding Using Dijkstra and A* Search.

Member 1 entry point. Opens the interactive grid (Member 2) with a selector
for Dijkstra (Member 3) and A* with either heuristic (Member 4).

    python main.py                      # 12 x 18 grid
    python main.py --rows 20 --cols 30  # custom size

The headless benchmarks (Member 5) are run separately:

    python run_experiments.py
"""

import argparse

from pathfinding.adapters import UI_SEARCHES
from pathfinding.grid_ui import show_grid


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rows", type=int, default=12, help="grid rows")
    parser.add_argument("--cols", type=int, default=18, help="grid columns")
    args = parser.parse_args()
    if args.rows < 1 or args.cols < 1 or args.rows * args.cols < 2:
        parser.error("the grid needs at least two cells")
    show_grid(UI_SEARCHES, args.rows, args.cols)


if __name__ == "__main__":
    main()
