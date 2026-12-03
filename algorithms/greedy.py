from core.frontier import PriorityFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("pq.pop_lowest(h)", "if seen already: skip it", "pq.push(neighbor, key=h)")
WHY = {"pick": "Greedy takes the cell that LOOKS closest to the goal (lowest h) and ignores the cost already paid.",
       "push": "A new cell is sorted by its estimate h only. Eager and fast, but it can be fooled by walls."}


@register("Greedy")
def greedy(problem, **kw):
    """Priority = heuristic only (h). Fast and eager, but can be fooled: not optimal."""
    return generic_search(problem, "Greedy", PriorityFrontier(), lambda g, h, dp: h, "seen", "h", PSEUDO, WHY)
