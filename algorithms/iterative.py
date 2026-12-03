"""Helper for algorithms that run the generic loop again and again with a growing limit."""
from core.step import SearchResult

TOTAL_STEPS = 30000


def run_rounds(name, problem, make_round, pseudo, why, kind="stack", key_label=None):
    """make_round(round_no, budget) -> (SearchResult, next_limit_or_None). Stops on success,
    when nothing was cut off (no solution) or when the recording budget is used up."""
    steps, expanded, max_frontier, final, truncated = [], 0, 0, None, False
    round_no = 0
    while True:
        budget = TOTAL_STEPS - len(steps)
        if budget < 3:
            truncated = True
            break
        r, more = make_round(round_no, budget)
        r.steps[0].reset = True
        steps.extend(r.steps)
        expanded += r.expanded
        max_frontier = max(max_frontier, r.max_frontier)
        final = r
        if r.path or r.truncated or not more:
            truncated = r.truncated
            break
        round_no += 1
    for i, st in enumerate(steps):
        st.index = i
    path = final.path if final else None
    return SearchResult(name, steps, path, final.cost if path else None, expanded, max_frontier,
                        key_label, kind, pseudo, why, truncated, {"rounds": round_no + 1})
