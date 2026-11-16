# Intelligent Pathfinding Using Dijkstra and A* Search

CSCI218 Foundations of Artificial Intelligence, University of Wollongong in Dubai, Autumn 2026. Group project, Topic 8.

An interactive 2D grid where you draw walls, move the start and goal, and watch Dijkstra's algorithm or A* search (Manhattan or Euclidean heuristic) find the shortest path. A separate headless script benchmarks the algorithms on random grids and plots the comparison.

## Install

Python 3.10 or newer.

```bash
git clone <repository-url>
cd csci218-pathfinding
python3 -m pip install -r requirements.txt
```

On Windows use `python` instead of `python3`.

## Run the interactive demo

The quickest way is to double-click `launch_demo.bat` (Windows) or `launch_demo.command` (macOS). It installs the libraries the first time and then opens the demo. On macOS, if the file will not open, run `chmod +x launch_demo.command` once in Terminal.

From a terminal:

```bash
python3 main.py
python3 main.py --rows 20 --cols 30
```

Left drag draws walls, right drag erases, and S or G can be dragged to a new cell. Scroll the mouse wheel to zoom in and out around the cursor. To move around a zoomed-in grid, drag with the middle mouse button, hold Shift and drag, or use the arrow keys. Press 0 or click **Reset view** to see the whole grid again. Pick an algorithm at the bottom left and click **Run search**. Visited cells turn yellow in the order they were expanded, then the final path turns green. The status line reports the number of moves and of nodes expanded.

## Run the experiments

```bash
python3 run_experiments.py
```

This runs 50 random grids for each combination of size (20, 50, 100) and wall density (10%, 20%, 30%). Every algorithm solves the same 450 grids. Output goes to `results/raw_results.csv`, `results/summary_results.csv` and nine charts in `charts/`. No window opens.

A quick check takes a few seconds:

```bash
python3 run_experiments.py --trials 3 --sizes 20 50 --densities 0.2
```

The `results/` and `charts/` folders in this repository hold the output of the full default run. Runtime depends on the computer, so report timings from a single machine. The seed is fixed (`--seed`, default 2182026), so the grids, node counts and path costs are identical on every run.

## Run the tests

```bash
python3 -m unittest discover -s tests -v
```

## Repository layout

```
csci218-pathfinding/
├── main.py                      entry point: opens the UI           (Member 1)
├── launch_demo.bat              double-click launcher, Windows      (Member 1)
├── launch_demo.command          double-click launcher, macOS        (Member 1)
├── run_experiments.py           headless benchmark and charts       (Member 5)
├── requirements.txt
├── pathfinding/
│   ├── adapters.py              shared interface for all algorithms (Member 1)
│   ├── grid_ui.py               interactive grid and animation      (Member 2)
│   ├── grid.py                  Grid class used by Dijkstra         (Member 3)
│   ├── result.py                SearchResult record                 (Member 3)
│   ├── dijkstra.py              Dijkstra's algorithm                (Member 3)
│   └── astar.py                 A* with two heuristics              (Member 4)
├── experiments/
│   ├── algorithm_adapter.py     algorithms given to the benchmark   (Member 5)
│   ├── grid_generator.py        reproducible random grids           (Member 5)
│   └── reference_algorithms.py  independent oracle used by tests    (Member 5)
├── results/                     CSV output of the full run
├── charts/                      nine comparison charts
└── tests/
    ├── test_dijkstra.py
    ├── test_astar.py
    └── test_integration.py
```

## How the parts fit together

All code shares these conventions: coordinates are `(row, column)`, movement is four-directional, each move costs 1, and an unreachable goal gives an empty path with cost `math.inf`. `nodes_expanded` counts each node taken off the priority queue and processed, including the goal.

The UI and the experiments describe a grid as a list of rows with `0` for open and `1` for wall. Dijkstra was written against a `Grid` class where a wall is `-1` and other numbers are terrain costs. `pathfinding/adapters.py` translates between the two, so `main.py` and `run_experiments.py` call every algorithm the same way.

## Team

| Member | Role |
| --- | --- |
| 1 | Integration, `main.py`, repository |
| 2 | Grid environment and interactive UI |
| 3 | Dijkstra's algorithm |
| 4 | A* search and heuristics |
| 5 | Automated experiments and data analysis |
