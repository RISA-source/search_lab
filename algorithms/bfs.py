from core.frontier import QueueFrontier
from .generic import generic_search
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("queue.pop_front()", "if seen already: skip it", "queue.push_back(neighbor)")
WHY = {"pick": "BFS always takes the OLDEST waiting cell (front of the queue), so cells closer to the start are finished first: the search grows in rings.",
       "push": "New cells join the BACK of the queue, behind everything already waiting."}


@register("BFS")
def bfs(problem, **kw):
    """Queue: oldest discovered cell first -> explores in rings, fewest steps."""
    return generic_search(problem, "BFS", QueueFrontier(), None, "seen", pseudo=PSEUDO, why=WHY)
