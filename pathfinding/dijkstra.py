import heapq
import itertools
import time

from .result import SearchResult, reconstruct_path


def dijkstra(grid, start, goal):
    for name, cell in (("start", start), ("goal", goal)):
        if not grid.in_bounds(cell):
            raise ValueError(f"{name} {cell} is outside the grid")
        if not grid.is_free(cell):
            raise ValueError(f"{name} {cell} is on a wall")

    result = SearchResult(algorithm="Dijkstra")
    t0 = time.perf_counter()

    best_cost = {start: 0.0}
    came_from = {}
    finished = set()
    ticket = itertools.count()
    todo = [(0.0, next(ticket), start)]
    result.nodes_generated = 1
    result.max_frontier = 1

    while todo:
        cost, _, current = heapq.heappop(todo)
        if current in finished:
            continue
        finished.add(current)
        result.nodes_expanded += 1
        result.visited_order.append(current)

        if current == goal:
            result.cost = cost
            break

        for nbr, step in grid.neighbours(current):
            if nbr in finished:
                continue
            new_cost = cost + step
            if new_cost < best_cost.get(nbr, float("inf")):
                best_cost[nbr] = new_cost
                came_from[nbr] = current
                heapq.heappush(todo, (new_cost, next(ticket), nbr))
                result.nodes_generated += 1

        result.max_frontier = max(result.max_frontier, len(todo))

    result.runtime_ms = (time.perf_counter() - t0) * 1000
    result.path = reconstruct_path(came_from, start, goal) if goal in finished else []
    return result
