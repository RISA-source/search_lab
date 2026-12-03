from core.frontier import PriorityFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("pq.pop_lowest(g)", "if no cheaper route: skip it", "pq.push(neighbor, key=g)")
WHY = {"pick": "UCS takes the cell with the LOWEST cost so far (g). Nothing cheaper is waiting, so this cell's cost is final.",
       "push": "A new cell is sorted into the list by its cost so far; it can jump straight to the front."}


@register("UCS")
def ucs(problem, **kw):
    """Priority = cost so far (g). Optimal for any non-negative costs."""
    return generic_search(problem, "UCS", PriorityFrontier(), lambda g, h, dp: g, "best", "g", PSEUDO, WHY)
