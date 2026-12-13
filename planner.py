"""Deterministic four-neighbour graph search with node reopening."""

from dataclasses import dataclass
from heapq import heappop, heappush
from math import inf, isfinite

import numpy as np

Cell = tuple[int, int]


@dataclass(frozen=True)
class Route:
    cells: tuple[Cell, ...]
    cost: float
    expansions: int
    peak_queue: int


def search(grid, start: Cell, goal: Cell, weight: float = 1.0) -> Route:
    """Positive entry cost >= 1. Zero is a wall. Empty path denotes failure."""
    grid = np.asarray(grid, dtype=float)
    if (
        grid.ndim != 2
        or not np.isfinite(grid).all()
        or ((grid != 0) & (grid < 1)).any()
    ):
        raise ValueError("expected a matrix of zeros or costs >= 1")
    rows, cols = grid.shape

    def free(p):
        return 0 <= p[0] < rows and 0 <= p[1] < cols and grid[p] > 0

    if not free(start) or not free(goal) or weight < 0 or not isfinite(weight):
        raise ValueError("invalid endpoint or heuristic weight")

    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    best = {start: 0.0}
    parent = {}
    queue = [(weight * h(start), 0.0, start)]
    count, peak = 0, 1
    while queue:
        _, negative, p = heappop(queue)
        if -negative != best[p]:
            continue
        count += 1
        if p == goal:
            path = [p]
            while p != start:
                p = parent[p]
                path.append(p)
            return Route(tuple(reversed(path)), best[goal], count, peak)
        r, c = p
        for n in ((r - 1, c), (r, c - 1), (r + 1, c), (r, c + 1)):
            if free(n):
                cost = best[p] + float(grid[n])
                if cost < best.get(n, inf):
                    best[n] = cost
                    parent[n] = p
                    heappush(queue, (cost + weight * h(n), -cost, n))
        peak = max(peak, len(queue))
    return Route((), inf, count, peak)


def terrain(seed: int, density: float, size=48):
    """Coupled maps across densities with patches of slow ground."""
    if not 0 <= density <= 1 or size < 5:
        raise ValueError("invalid map parameters")
    rng = np.random.default_rng(seed)
    walls = rng.random((size, size)) < density
    grid = np.ones_like(walls, dtype=int)
    for r, c in rng.integers(0, size, (size // 2, 2)):
        grid[r : r + 5, c : c + 4] = 4
    grid[walls] = 0
    start = (size // 2, 1)
    goal = (size // 2, size - 2)
    grid[start] = grid[goal] = 1
    return grid, start, goal


WEIGHTS = {"Dijkstra": 0, "A-star": 1, "W1.5": 1.5, "W2.5": 2.5}


def trial(seed, density):
    grid, s, g = terrain(seed, density)
    reference = None
    for name, w in WEIGHTS.items():
        route = search(grid, s, g, w)
        if reference is None:
            reference = route.cost
        assert isfinite(reference) == bool(route.cells)
        if w <= 1:
            assert reference == route.cost
        if route.cells:
            assert sum(grid[p] for p in route.cells[1:]) == route.cost
            assert route.cost <= max(1, w) * reference
        yield (
            name,
            {
                "expansions": route.expansions,
                "peak": route.peak_queue,
                "solved": int(bool(route.cells)),
                "cost": route.cost if route.cells else None,
                "excess": 100 * (route.cost / reference - 1) if route.cells else None,
            },
        )
