from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass
class Step:
    """One tick of the search, recorded so a player can scrub back and forth."""
    index: int
    picked: Any                      # state taken out of the frontier (None at step 0)
    parent: Any                      # where `picked` was reached from
    examined: list                   # (neighbor, "added"|"skipped", detail, g)
    frontier: list                   # (state, key, flag) next-pick first; flag "", "dup" or "stale"
    frontier_total: int              # live entries in the frontier (list above is capped)
    caption: str
    is_goal: bool = False
    side: int = 0                    # 0 = normal / forward search, 1 = backward search
    reset: bool = False              # iterative algorithms: a new round starts, wipe the picture
    lines: tuple = ()                # which pseudo-code lines ran this step
    picked_g: Any = None
    frontier2: list = field(default_factory=list)   # second frontier (bidirectional)
    frontier2_total: int = 0


@dataclass
class SearchResult:
    algorithm: str
    steps: List[Step]
    path: Optional[list]
    cost: Optional[float]
    expanded: int
    max_frontier: int
    key_label: Optional[str] = None  # "g", "h" or "f" for priority-queue algorithms
    kind: str = "queue"              # "queue" | "stack" | "priority": picks the frontier picture
    pseudo: list = field(default_factory=list)   # [(line_key, text), ...]
    why: dict = field(default_factory=dict)      # plain-English reasons for 'lesson mode'
    truncated: bool = False          # stopped by the step limit, not finished
    info: dict = field(default_factory=dict)
