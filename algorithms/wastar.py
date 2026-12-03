from core.frontier import PriorityFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("pq.pop_lowest(g+2h)", "if no cheaper route: skip it", "pq.push(neighbor, key=g+2h)")
WHY = {"pick": "Weighted A* trusts the heuristic twice as much (f = g + 2h): it rushes toward the goal, exploring less but possibly returning a longer path.",
       "push": "A new cell is sorted by g + 2h."}


@register("WA*")
def wastar(problem, weight=2, **kw):
    """Weighted A*: f = g + w*h. Faster, but the path can be up to w times too costly."""
    return generic_search(problem, "WA*", PriorityFrontier(), lambda g, h, dp: g + weight * h, "best", "f",
                          PSEUDO, WHY)
