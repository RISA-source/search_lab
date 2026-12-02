from core.frontier import QueueFrontier
from .generic import generic_search
from .registry import register


@register("BFS")
def bfs(problem):
    """Queue: oldest discovered cell first -> explores in rings, fewest steps."""
    return generic_search(problem, "BFS", QueueFrontier(), None, "seen")
