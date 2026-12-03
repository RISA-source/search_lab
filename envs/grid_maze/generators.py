"""Seeded maze generators. Same (size, seed, options) -> exactly the same maze, always.

Every generator has the same signature, so the UI can switch between them:
    gen(rows, cols, seed, braid=0.0, mud=0.0, heuristic=..., moves=4) -> GridMaze
`rows`/`cols` count maze *cells*; the grid is (2*rows+1) x (2*cols+1) with walls in between.
"""
import random

from .environment import GridMaze

MUD_COST = 5


def _finish(grid, seed, mud, heuristic="manhattan", moves=4):
    H, W = len(grid), len(grid[0])
    start, goal = (1, 1), (H - 2, W - 2)
    weights = None
    if mud > 0:
        mrng = random.Random(seed + 1)  # separate stream: mud never changes the layout
        weights = [[1] * W for _ in range(H)]
        for r in range(H):
            for c in range(W):
                if grid[r][c] == 0 and (r, c) not in (start, goal) and mrng.random() < mud:
                    weights[r][c] = MUD_COST
    return GridMaze(grid, start, goal, weights, seed, heuristic, moves)


def backtracker(rows, cols, seed, braid=0.0, mud=0.0, heuristic="manhattan", moves=4):
    """Recursive backtracker (a randomized DFS!) -> a perfect maze: exactly one route
    between any two cells. `braid` (0..1) then knocks down that fraction of the remaining
    walls that separate two open cells, creating loops, so many routes exist."""
    rng = random.Random(seed)
    H, W = 2 * rows + 1, 2 * cols + 1
    grid = [[1] * W for _ in range(H)]
    grid[1][1] = 0
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        options = [(r + dr, c + dc, dr, dc)
                   for dr, dc in ((-2, 0), (0, 2), (2, 0), (0, -2))
                   if 0 < r + dr < H and 0 < c + dc < W and grid[r + dr][c + dc] == 1]
        if options:
            nr, nc, dr, dc = rng.choice(options)
            grid[r + dr // 2][c + dc // 2] = 0
            grid[nr][nc] = 0
            stack.append((nr, nc))
        else:
            stack.pop()

    if braid > 0:
        candidates = []
        for r in range(1, H - 1):
            for c in range(1, W - 1):
                if grid[r][c] == 1:
                    horiz = r % 2 == 1 and c % 2 == 0 and grid[r][c - 1] == 0 and grid[r][c + 1] == 0
                    vert = r % 2 == 0 and c % 2 == 1 and grid[r - 1][c] == 0 and grid[r + 1][c] == 0
                    if horiz or vert:
                        candidates.append((r, c))
        for r, c in candidates:
            if rng.random() < braid:
                grid[r][c] = 0
    return _finish(grid, seed, mud, heuristic, moves)


def random_walls(rows, cols, seed, braid=0.0, mud=0.0, heuristic="manhattan", moves=4, density=0.28):
    """Open field with random walls. May have NO solution, which is a useful test too."""
    rng = random.Random(seed)
    H, W = 2 * rows + 1, 2 * cols + 1
    grid = [[1 if rng.random() < density else 0 for _ in range(W)] for _ in range(H)]
    for r in range(H):
        grid[r][0] = grid[r][W - 1] = 1
    for c in range(W):
        grid[0][c] = grid[H - 1][c] = 1
    grid[1][1] = grid[H - 2][W - 2] = 0
    return _finish(grid, seed, mud, heuristic, moves)


GENERATORS = {"backtracker": backtracker, "random_walls": random_walls}
