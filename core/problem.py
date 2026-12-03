from abc import ABC, abstractmethod


class Problem(ABC):
    """What every environment must answer. Algorithms only ever talk to this."""
    heuristic_name = "none"
    step_limit = 5000   # recording cap: protects memory on huge state spaces

    @abstractmethod
    def start(self):
        """The state where the search begins."""

    @abstractmethod
    def is_goal(self, state) -> bool:
        """Have we arrived?"""

    @abstractmethod
    def neighbors(self, state):
        """List of states reachable in one move (in a fixed, deterministic order)."""

    def cost(self, state, next_state) -> float:
        """Price of one move. Default 1 (every move costs the same)."""
        return 1

    def heuristic(self, state) -> float:
        """Optimistic guess of remaining cost. Only informed algorithms use it."""
        return 0

    def goal_state(self):
        """The ONE goal state if there is one (needed by bidirectional search), else None."""
        return None

    def describe(self, state) -> str:
        """Short text for captions."""
        return str(state).replace(" ", "")

    def short(self, state) -> str:
        """Even shorter text for list boxes."""
        return self.describe(state).strip("()")
