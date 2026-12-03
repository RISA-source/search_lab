"""Three frontiers. The ONLY thing that differs between BFS, DFS, UCS, Greedy and A*."""
import heapq
import itertools
from collections import deque


class QueueFrontier:
    """First in, first out  ->  BFS."""
    kind, front_name, back_name = "queue", "front", "back"

    def __init__(self):
        self._q = deque()

    def push(self, state, priority=0):
        self._q.append(state)

    def pop(self):
        return self._q.popleft()

    def ordered(self):
        return [(s, None) for s in self._q]

    def __len__(self):
        return len(self._q)


class StackFrontier:
    """Last in, first out  ->  DFS. The newest item is picked next."""
    kind, front_name, back_name = "stack", "top", "bottom"

    def __init__(self):
        self._s = []

    def push(self, state, priority=0):
        self._s.append(state)

    def pop(self):
        return self._s.pop()

    def ordered(self):
        return [(s, None) for s in reversed(self._s)]

    def __len__(self):
        return len(self._s)


class PriorityFrontier:
    """Smallest priority first  ->  UCS (g), Greedy (h), A* (g+h)."""
    kind, front_name, back_name = "priority", "front", "back"

    def __init__(self):
        self._h = []
        self._count = itertools.count()  # tie-break: older entries first

    def push(self, state, priority=0):
        heapq.heappush(self._h, (priority, next(self._count), state))

    def pop(self):
        return heapq.heappop(self._h)[2]

    def ordered(self):
        return [(s, p) for p, _, s in sorted(self._h, key=lambda e: (e[0], e[1]))]

    def __len__(self):
        return len(self._h)
