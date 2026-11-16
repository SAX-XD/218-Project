"""Headless, reproducible benchmark for Dijkstra and A*.

Usage:
    python run_experiments.py --trials 50 --sizes 20 50 100 --densities 0.1 0.2 0.3

Runs 50 PAIRED random grids per size/density, meaning 50 trials for EACH
algorithm under EACH condition. Saves raw CSV, summary CSV and PNG charts.
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
import random
import statistics
import time

# Use a non-interactive backend BEFORE pyplot is imported.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.algorithm_adapter import ALGORITHMS, ALGORITHM_SOURCE
from experiments.grid_generator import generate_grid

BASE = Path(__file__).resolve().parent
FIELDS = ["algorithm_source", "algorithm", "size", "density", "trial", "seed",
          "runtime_ms", "nodes_expanded", "path_cost", "success"]


def validate_path(grid, start, goal, result):
    """Reject false success, invalid paths, and inconsistent path costs."""
    if not isinstance(result, dict) or not {"path", "path_cost", "nodes_expanded"} <= result.keys():
        raise ValueError("Algorithm must return path, path_cost, nodes_expanded")
    path, cost, nodes = result["path"], result["path_cost"], result["nodes_expanded"]
    if not isinstance(nodes, int) or nodes < 0:
        raise ValueError("nodes_expanded must be a non-negative integer")
    if not path:
        if not math.isinf(cost):
            raise ValueError("Unsolved grids must return path_cost=inf")
        return False
    if path[0] != start or path[-1] != goal:
        raise ValueError("Path must begin at start and end at goal")
    for r, c in path:
        if not (0 <= r < len(grid) and 0 <= c < len(grid[0])) or grid[r][c] != 0:
            raise ValueError("Path contains a blocked or out-of-bounds cell")
    if any(abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1 for a, b in zip(path, path[1:])):
        raise ValueError("Path contains an illegal move")
    if not math.isclose(cost, len(path) - 1, abs_tol=1e-8):
        raise ValueError("Path cost must equal the number of unit-cost moves")
    return True


def summarize(rows):
    output = []
    group_keys = sorted({(r["algorithm"], r["size"], r["density"]) for r in rows})
    for algorithm, size, density in group_keys:
        subset = [r for r in rows if (r["algorithm"], r["size"], r["density"]) == (algorithm, size, density)]
        solved = [r for r in subset if r["success"]]
        rec = {"algorithm_source": ALGORITHM_SOURCE, "algorithm": algorithm,
               "size": size, "density": density, "trials": len(subset),
               "solved": len(solved), "success_rate": len(solved) / len(subset)}
        for field in ("runtime_ms", "nodes_expanded"):
            values = [r[field] for r in subset]
            rec[f"{field}_mean"] = statistics.mean(values)
            rec[f"{field}_std"] = statistics.stdev(values) if len(values) > 1 else 0.0
        # Unsolved paths have infinite cost: calculate mean/SD ONLY for solved cases.
        costs = [r["path_cost"] for r in solved]
        rec["path_cost_mean_solved"] = statistics.mean(costs) if costs else ""
        rec["path_cost_std_solved"] = statistics.stdev(costs) if len(costs) > 1 else (0.0 if costs else "")
        output.append(rec)
    return output


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def make_charts(summary, output):
    sizes = sorted({r["size"] for r in summary})
    densities = sorted({r["density"] for r in summary})
    for density in densities:
        records = [r for r in summary if r["density"] == density]
        for field, ylabel, filename in (
            ("nodes_expanded", "Mean nodes expanded", "nodes_expanded"),
            ("runtime_ms", "Mean runtime (ms)", "runtime"),
            ("path_cost", "Mean path cost (successful trials)", "path_cost"),
        ):
            plt.figure(figsize=(7.5, 4.8))
            for algorithm in ALGORITHMS:
                series = {r["size"]: r for r in records if r["algorithm"] == algorithm}
                x, y, errs = [], [], []
                for size in sizes:
                    r = series.get(size)
                    if r is None:
                        continue
                    mean_key = f"{field}_mean" if field != "path_cost" else "path_cost_mean_solved"
                    std_key = f"{field}_std" if field != "path_cost" else "path_cost_std_solved"
                    if r[mean_key] == "":
                        continue
                    x.append(size)
                    y.append(r[mean_key])
                    errs.append(r[std_key])
                if x:
                    plt.errorbar(x, y, yerr=errs, marker="o", capsize=4, label=algorithm)
            plt.xlabel("Grid width (N for N × N)")
            plt.ylabel(ylabel)
            plt.title(f"{ylabel} by grid size — {density:.0%} walls")
            plt.xticks(sizes)
            plt.grid(alpha=0.25)
            plt.legend()
            plt.tight_layout()
            plt.savefig(output / f"{filename}_density_{int(round(density*100)):02d}.png", dpi=160)
            plt.close()


def run(trials, sizes, densities, master_seed, output_dir):
    rng = random.Random(master_seed)
    rows = []
    for size in sizes:
        for density in densities:
            for trial in range(1, trials + 1):
                seed = rng.getrandbits(63)
                grid = generate_grid(size, density, seed)
                start, goal = (0, 0), (size - 1, size - 1)
                outcomes = {}
                # Paired design: ALL algorithms see the exact same immutable grid content.
                for algorithm, solve in ALGORITHMS.items():
                    t0 = time.perf_counter_ns()
                    result = solve(grid, start, goal)
                    elapsed_ms = (time.perf_counter_ns() - t0) / 1_000_000
                    success = validate_path(grid, start, goal, result)
                    outcomes[algorithm] = (success, result["path_cost"])
                    rows.append({"algorithm_source": ALGORITHM_SOURCE,
                                 "algorithm": algorithm, "size": size, "density": density,
                                 "trial": trial, "seed": seed,
                                 "runtime_ms": elapsed_ms,
                                 "nodes_expanded": result["nodes_expanded"],
                                 "path_cost": result["path_cost"], "success": success})
                # Every algorithm is optimal here (Dijkstra, and A* with an
                # admissible heuristic), so all must agree on solvability and cost.
                results = list(outcomes.values())
                for success, cost in results[1:]:
                    if success != results[0][0] or not math.isclose(cost, results[0][1]):
                        raise AssertionError(f"Algorithms disagree on trial size={size}, density={density}, seed={seed}")
            print(f"Finished N={size}, walls={density:.0%}: {trials} paired trials", flush=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(rows)
    write_csv(output_dir / "raw_results.csv", rows)
    write_csv(output_dir / "summary_results.csv", summary)
    chart_dir = output_dir.parent / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    make_charts(summary, chart_dir)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=50, help="Paired trials per grid size and density")
    parser.add_argument("--sizes", nargs="+", type=int, default=[20, 50, 100])
    parser.add_argument("--densities", nargs="+", type=float, default=[0.1, 0.2, 0.3])
    parser.add_argument("--seed", type=int, default=2182026)
    parser.add_argument("--output-dir", type=Path, default=BASE / "results")
    args = parser.parse_args()
    if args.trials < 2 or any(size < 2 for size in args.sizes) or any(not 0 <= d < 1 for d in args.densities):
        parser.error("trials >= 2, sizes >= 2, densities in [0,1) required")
    summary = run(args.trials, args.sizes, args.densities, args.seed, args.output_dir)
    print(f"\nAlgorithm source: {ALGORITHM_SOURCE}\n")
    print(f"{'Algo':<15} {'N':>4} {'Walls':>6} {'Solved':>7} {'Time(ms)':>12} {'Nodes':>11} {'Cost*':>9}")
    for r in summary:
        print(f"{r['algorithm']:<15} {r['size']:>4} {r['density']:>6.0%} "
              f"{r['solved']:>3}/{r['trials']:<3} {r['runtime_ms_mean']:>12.3f} "
              f"{r['nodes_expanded_mean']:>11.1f} {str(round(r['path_cost_mean_solved'], 1)) if r['path_cost_mean_solved'] != '' else 'N/A':>9}")
    print("*Path cost averaged across solved trials only.")
    print("Timing reflects the local computer, Python version and runtime load; rerun on target machine.")


if __name__ == "__main__":
    main()
