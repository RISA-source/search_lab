from core.problem import Problem


class GridMaze(Problem):
    """grid[r][c]: 0 = open, 1 = wall.  weights[r][c]: cost of ENTERING that cell (default 1)."""
    MOVES = ((-1, 0), (0, 1), (1, 0), (0, -1))  # up, right, down, left

    def __init__(self, grid, start, goal, weights=None, seed=None):
        self.grid, self.weights = grid, weights
        self.rows, self.cols = len(grid), len(grid[0])
        self._start, self.goal, self.seed = start, goal, seed

    def start(self):
        return self._start

    def is_goal(self, state):
        return state == self.goal

    def neighbors(self, state):
        r, c = state
        out = []
        for dr, dc in self.MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid[nr][nc] == 0:
                out.append((nr, nc))
        return out

    def cost(self, state, next_state):
        if self.weights is None:
            return 1
        return self.weights[next_state[0]][next_state[1]]

    def heuristic(self, state):
        # Manhattan distance: never overestimates when every move costs >= 1
        return abs(state[0] - self.goal[0]) + abs(state[1] - self.goal[1])
