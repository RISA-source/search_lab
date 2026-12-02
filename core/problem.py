from abc import ABC, abstractmethod


class Problem(ABC):
    """What every environment must answer. Algorithms only ever talk to this."""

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

    def describe(self, state) -> str:
        """Short text for captions."""
        return str(state).replace(" ", "")
