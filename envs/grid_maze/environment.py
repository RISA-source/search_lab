import math

from core.problem import Problem


class GridMaze(Problem):
    """grid[r][c]: 0 = open, 1 = wall.  weights[r][c]: cost of ENTERING that cell (default 1).

    moves=4: up/right/down/left.  moves=8 adds diagonals (cost x1.4, no corner cutting).
    heuristic: manhattan (octile with 8 moves), euclidean, zero, or overestimate (3x manhattan,
    deliberately NOT admissible: shows A* losing optimality).
    """
    ORTH = ((-1, 0), (0, 1), (1, 0), (0, -1))   # up, right, down, left
    DIAG = ((-1, 1), (1, 1), (1, -1), (-1, -1))
    DIAG_COST = 1.4
    HEURISTICS = ("manhattan", "euclidean", "zero", "overestimate")

    def __init__(self, grid, start, goal, weights=None, seed=None, heuristic="manhattan", moves=4):
        self.grid, self.weights = grid, weights
        self.rows, self.cols = len(grid), len(grid[0])
        self._start, self.goal, self.seed = start, goal, seed
        self.heur, self.moves = heuristic, moves

    @property
    def heuristic_name(self):
        if self.heur == "manhattan":
            return "octile" if self.moves == 8 else "manhattan"
        return {"overestimate": "3x manhattan (too big!)"}.get(self.heur, self.heur)

    # --- Problem interface -------------------------------------------
    def start(self):
        return self._start

    def goal_state(self):
        return self.goal

    def is_goal(self, state):
        return state == self.goal

    def _open(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] == 0

    def neighbors(self, state):
        r, c = state
        out = [(r + dr, c + dc) for dr, dc in self.ORTH if self._open(r + dr, c + dc)]
        if self.moves == 8:
            for dr, dc in self.DIAG:
                if self._open(r + dr, c + dc) and self._open(r + dr, c) and self._open(r, c + dc):
                    out.append((r + dr, c + dc))
        return out

    def cost(self, state, nxt):
        base = 1 if self.weights is None else self.weights[nxt[0]][nxt[1]]
        diagonal = state[0] != nxt[0] and state[1] != nxt[1]
        return base * self.DIAG_COST if diagonal else base

    def heuristic(self, state):
        dx, dy = abs(state[0] - self.goal[0]), abs(state[1] - self.goal[1])
        manh = dx + dy
        if self.moves == 8:
            manh = (dx + dy) + (self.DIAG_COST - 2) * min(dx, dy)   # octile
        if self.heur == "zero":
            return 0
        if self.heur == "overestimate":
            return 3 * manh
        if self.heur == "euclidean":
            return min(math.hypot(dx, dy), manh)
        return manh

    # --- editing + saving (used by the mouse tools) -------------------
    def set_wall(self, state, wall):
        r, c = state
        if state in (self._start, self.goal) or not (0 < r < self.rows - 1 and 0 < c < self.cols - 1):
            return False
        self.grid[r][c] = 1 if wall else 0
        return True

    def move_start(self, state):
        if self._open(*state) and state != self.goal:
            self._start = state
            return True
        return False

    def move_goal(self, state):
        if self._open(*state) and state != self._start:
            self.goal = state
            return True
        return False

    def to_dict(self):
        return {"grid": self.grid, "start": list(self._start), "goal": list(self.goal),
                "weights": self.weights, "seed": self.seed, "heuristic": self.heur, "moves": self.moves}

    @classmethod
    def from_dict(cls, d):
        return cls(d["grid"], tuple(d["start"]), tuple(d["goal"]), d.get("weights"),
                   d.get("seed"), d.get("heuristic", "manhattan"), d.get("moves", 4))
