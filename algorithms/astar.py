from core.frontier import PriorityFrontier
from .generic import generic_search
from .registry import register


@register("A*")
def astar(problem):
    """Priority = cost so far + heuristic (g + h). Optimal if h never overestimates."""
    return generic_search(problem, "A*", PriorityFrontier(), lambda g, h: g + h, "best", "f")
