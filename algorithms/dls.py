from core.frontier import StackFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("stack.pop_top()", "if depth > limit: skip it", "stack.push_top(neighbor)")
WHY = {"pick": "Depth-limited DFS: newest cell first, but it refuses to go deeper than the limit. Too small a limit and it can miss the goal completely.",
       "push": "Cells beyond the depth limit are never added, so they are cut off."}


@register("DLS")
def dls(problem, limit=60, **kw):
    """DFS with a depth limit (adjust with [ and ] in the player)."""
    return generic_search(problem, f"DLS", StackFrontier(), None, "depth", pseudo=PSEUDO, why=WHY,
                          depth_limit=limit, start_caption=f"Depth-limited DFS, limit = {limit}. Start.")
