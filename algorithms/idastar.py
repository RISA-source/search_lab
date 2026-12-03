from core.frontier import StackFrontier
from .generic import generic_search
from .iterative import run_rounds
from .pseudo import pseudo
from .registry import register

PSEUDO = pseudo("stack.pop_top()", "if g+h > limit: skip it", "stack.push_top(neighbor)",
                outer="for limit in f0, next f, ...:")
WHY = {"pick": "IDA*: depth-first search, but cells whose f = g + h exceeds the current limit are cut off.",
       "push": "If the round fails, the new limit is the smallest f that was cut off. A*'s guidance with DFS's small memory."}


@register("IDA*")
def idastar(problem, **kw):
    state = {"limit": problem.heuristic(problem.start())}

    def make_round(i, budget):
        lim = state["limit"]
        r = generic_search(problem, "IDA*", StackFrontier(), None, "best", pseudo=PSEUDO, why=WHY,
                           f_limit=lim, step_limit=budget,
                           start_caption=f"Round {i + 1}: f limit = {lim:g}. Start over.")
        nxt = r.info["next_f"]
        if nxt is not None:
            state["limit"] = nxt
        return r, nxt is not None
    return run_rounds("IDA*", problem, make_round, PSEUDO, WHY)
