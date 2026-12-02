from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple


@dataclass
class Step:
    """One tick of the search, recorded so a player can scrub back and forth."""
    index: int
    picked: Any                      # state taken out of the frontier (None at step 0)
    parent: Any                      # where `picked` was reached from
    examined: List[Tuple[Any, str, str]]  # (neighbor, "added"|"skipped", detail)
    frontier: List[Tuple[Any, Any]]  # (state, priority key) in the order they'll be picked
    caption: str
    is_goal: bool = False


@dataclass
class SearchResult:
    algorithm: str
    steps: List[Step]
    path: Optional[list]             # list of states start..goal, or None
    cost: Optional[float]
    expanded: int
    max_frontier: int
    key_label: Optional[str] = None  # "g", "h" or "f" for priority-queue algorithms
