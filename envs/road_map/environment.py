import math
import random

from core.problem import Problem

SCALE = 100


class RoadMap(Problem):
    """Cities on a map joined by roads. State = city index. Cost = road length."""
    HEURISTICS = ("straight-line", "zero", "overestimate")

    def __init__(self, pos, roads, start, goal, heuristic="straight-line", seed=None):
        self.pos, self.roads, self._start, self.goal = pos, roads, start, goal
        self.heur, self.seed = heuristic, seed
        self.names = [chr(65 + i % 26) + (str(i // 26) if i >= 26 else "") for i in range(len(pos))]
        self._cost = {(a, b): c for a, nb in roads.items() for b, c in nb}

    @property
    def heuristic_name(self):
        return {"overestimate": "2x straight-line (too big!)"}.get(self.heur, self.heur)

    def start(self):
        return self._start

    def goal_state(self):
        return self.goal

    def is_goal(self, state):
        return state == self.goal

    def neighbors(self, state):
        return [b for b, _ in self.roads[state]]

    def cost(self, a, b):
        return self._cost[(a, b)]

    def heuristic(self, state):
        if self.heur == "zero":
            return 0
        d = math.dist(self.pos[state], self.pos[self.goal]) * SCALE
        d = math.floor(d)
        return 2 * d if self.heur == "overestimate" else d

    def describe(self, state):
        return self.names[state]

    short = describe


def make_road_map(seed, cities=18, links=2, heuristic="straight-line"):
    rng = random.Random(seed)
    pos = []
    while len(pos) < cities:                       # keep cities apart so the picture stays readable
        p = (rng.random(), rng.random())
        if all(math.dist(p, q) > 0.5 / math.sqrt(cities) for q in pos):
            pos.append(p)
    edge = {}

    def add(i, j):
        c = max(1, math.ceil(math.dist(pos[i], pos[j]) * SCALE))  # ceil keeps the heuristic admissible
        edge[(i, j)] = edge[(j, i)] = c

    for i in range(cities):
        near = sorted((j for j in range(cities) if j != i), key=lambda j: math.dist(pos[i], pos[j]))
        for j in near[:links]:
            add(i, j)
    comp = list(range(cities))   # connect any islands with their closest bridge

    def find(x):
        while comp[x] != x:
            comp[x] = comp[comp[x]]
            x = comp[x]
        return x
    for (i, j) in list(edge):
        comp[find(i)] = find(j)
    while len({find(i) for i in range(cities)}) > 1:
        i, j = min(((a, b) for a in range(cities) for b in range(cities) if find(a) != find(b)),
                   key=lambda ab: math.dist(pos[ab[0]], pos[ab[1]]))
        add(i, j)
        comp[find(i)] = find(j)
    roads = {i: sorted((b, c) for (a, b), c in edge.items() if a == i) for i in range(cities)}
    start = min(range(cities), key=lambda i: pos[i][0])
    goal = max(range(cities), key=lambda i: pos[i][0])
    return RoadMap(pos, roads, start, goal, heuristic, seed)
