import heapq
import time

def gbfs(grid, start, goal, heuristic_fn):
    """Greedy Best-First Search. Returns (path, visited_order, frontier_snapshots, cost, time_ms)"""
    t0 = time.time()
    open_heap = []
    heapq.heappush(open_heap, (heuristic_fn(start, goal), start))
    came_from = {start: None}
    visited = []
    frontier_snapshots = []  # list of frontier sets over time

    while open_heap:
        _, current = heapq.heappop(open_heap)
        visited.append(current)

        if current == goal:
            path = reconstruct_path(came_from, start, goal)
            elapsed = (time.time() - t0) * 1000
            return path, visited, elapsed

        for nb in grid.neighbors(current):
            if nb not in came_from:
                came_from[nb] = current
                heapq.heappush(open_heap, (heuristic_fn(nb, goal), nb))

    elapsed = (time.time() - t0) * 1000
    return None, visited, elapsed


def astar(grid, start, goal, heuristic_fn):
    """A* Search. Returns (path, visited_order, cost, time_ms)"""
    t0 = time.time()
    open_heap = []
    heapq.heappush(open_heap, (0, start))
    came_from = {start: None}
    g_score = {start: 0}
    visited = []

    while open_heap:
        _, current = heapq.heappop(open_heap)
        visited.append(current)

        if current == goal:
            path = reconstruct_path(came_from, start, goal)
            elapsed = (time.time() - t0) * 1000
            return path, visited, elapsed

        for nb in grid.neighbors(current):
            tentative_g = g_score[current] + 1
            if nb not in g_score or tentative_g < g_score[nb]:
                g_score[nb] = tentative_g
                f = tentative_g + heuristic_fn(nb, goal)
                came_from[nb] = current
                heapq.heappush(open_heap, (f, nb))

    elapsed = (time.time() - t0) * 1000
    return None, visited, elapsed


def reconstruct_path(came_from, start, goal):
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path