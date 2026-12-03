import random

from core.problem import Problem

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)   # 0 is the blank


class EightPuzzle(Problem):
    """State = tuple of 9 numbers (row by row). A move slides one tile into the blank."""
    step_limit = 6000
    HEURISTICS = ("manhattan", "misplaced", "zero")

    def __init__(self, start, heuristic="manhattan", seed=None):
        self._start, self.heur, self.seed = tuple(start), heuristic, seed

    @property
    def heuristic_name(self):
        return self.heur

    def start(self):
        return self._start

    def goal_state(self):
        return GOAL

    def is_goal(self, state):
        return state == GOAL

    def neighbors(self, state):
        b = state.index(0)
        r, c = divmod(b, 3)
        out = []
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):   # blank moves up/right/down/left
            nr, nc = r + dr, c + dc
            if 0 <= nr < 3 and 0 <= nc < 3:
                t = list(state)
                n = nr * 3 + nc
                t[b], t[n] = t[n], t[b]
                out.append(tuple(t))
        return out

    def heuristic(self, state):
        if self.heur == "zero":
            return 0
        if self.heur == "misplaced":
            return sum(1 for i, v in enumerate(state) if v and v != GOAL[i])
        total = 0
        for i, v in enumerate(state):
            if v:
                g = GOAL.index(v)
                total += abs(i // 3 - g // 3) + abs(i % 3 - g % 3)
        return total

    def describe(self, state):
        return "".join("_" if v == 0 else str(v) for v in state)

    short = describe


def scramble(seed, depth):
    """Random walk away from the goal, so the puzzle is always solvable in <= depth moves."""
    rng = random.Random(seed)
    p = EightPuzzle(GOAL)
    s, prev = GOAL, None
    for _ in range(depth):
        options = [n for n in p.neighbors(s) if n != prev]
        prev, s = s, rng.choice(options)
    return s
