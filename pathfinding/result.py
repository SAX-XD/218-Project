from dataclasses import dataclass, field


@dataclass
class SearchResult:
    algorithm: str
    path: list = field(default_factory=list)
    cost: float = float("inf")
    nodes_expanded: int = 0
    nodes_generated: int = 0
    max_frontier: int = 0
    runtime_ms: float = 0.0
    visited_order: list = field(default_factory=list)

    @property
    def found(self):
        return bool(self.path)

    def __str__(self):
        status = f"cost={self.cost:.3f}" if self.found else "NO PATH"
        return f"{self.algorithm}: {status}, expanded={self.nodes_expanded}, runtime={self.runtime_ms:.3f} ms"


def reconstruct_path(came_from, start, goal):
    # walk backwards from the goal using the came_from notebook
    if goal != start and goal not in came_from:
        return []
    path = [goal]
    while path[-1] != start:
        path.append(came_from[path[-1]])
    path.reverse()
    return path
