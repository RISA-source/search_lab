from core.frontier import StackFrontier
from .generic import generic_search
from .iterative import run_rounds
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("stack.pop_top()", "if depth > limit: skip it", "stack.push_top(neighbor)",
                outer="for limit in 0, 1, 2, 3, ...:")
WHY = {"pick": "Iterative deepening: run depth-limited DFS with limit 0, then 1, then 2... It uses DFS's tiny memory but finds the shallowest goal like BFS.",
       "push": "Each round forgets everything and starts over with a bigger limit. Wasteful, but the repeated work is small compared to the last round."}


@register("IDDFS")
def iddfs(problem, **kw):
    def make_round(i, budget):
        r = generic_search(problem, "IDDFS", StackFrontier(), None, "depth", pseudo=PSEUDO, why=WHY,
                           depth_limit=i, step_limit=budget,
                           start_caption=f"Round {i + 1}: depth limit = {i}. Start over from scratch.")
        return r, r.info["cut"]
    return run_rounds("IDDFS", problem, make_round, PSEUDO, WHY)
