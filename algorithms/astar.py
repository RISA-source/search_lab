from core.frontier import PriorityFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("pq.pop_lowest(g+h)", "if no cheaper route: skip it", "pq.push(neighbor, key=g+h)")
WHY = {"pick": "A* takes the lowest f = g + h: cost already paid plus the optimistic estimate still to go.",
       "push": "A new cell is sorted by f. Its g keeps it honest, its h pulls the search toward the goal."}


@register("A*")
def astar(problem, **kw):
    """Priority = cost so far + heuristic (g + h). Optimal if h never overestimates."""
    return generic_search(problem, "A*", PriorityFrontier(), lambda g, h, dp: g + h, "best", "f", PSEUDO, WHY)
