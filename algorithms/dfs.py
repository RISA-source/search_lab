from core.frontier import StackFrontier
from .generic import generic_search
from .registry import register


@register("DFS")
def dfs(problem):
    """Stack: newest discovered cell first -> dives deep like a snake, not optimal."""
    return generic_search(problem, "DFS", StackFrontier(), None, "stack")
