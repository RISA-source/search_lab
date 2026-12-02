from core.frontier import PriorityFrontier
from .generic import generic_search
from .registry import register


@register("Greedy")
def greedy(problem):
    """Priority = heuristic only (h). Fast and eager, but can be fooled: not optimal."""
    return generic_search(problem, "Greedy", PriorityFrontier(), lambda g, h: h, "seen", "h")
