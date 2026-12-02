from core.frontier import PriorityFrontier
from .generic import generic_search
from .registry import register


@register("UCS")
def ucs(problem):
    """Priority = cost so far (g). Optimal for any non-negative costs."""
    return generic_search(problem, "UCS", PriorityFrontier(), lambda g, h: g, "best", "g")
