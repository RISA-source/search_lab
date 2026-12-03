from core.frontier import StackFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("stack.pop_top()", "if explored already: skip it", "stack.push_top(neighbor)")
WHY = {"pick": "DFS takes the NEWEST cell (top of the stack), so it keeps diving deeper along one route.",
       "push": "New cells land on TOP of the stack and are picked next. At a dead end nothing is added, so it backs up to an older cell lower in the pile."}


@register("DFS")
def dfs(problem, **kw):
    """Stack: newest discovered cell first -> dives deep like a snake, not optimal."""
    return generic_search(problem, "DFS", StackFrontier(), None, "stack", pseudo=PSEUDO, why=WHY)
