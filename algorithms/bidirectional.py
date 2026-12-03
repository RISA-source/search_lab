from collections import deque

from core.step import Step, SearchResult
from core.util import num
from .generic import KEEP
from .registry import register

PSEUDO = [("init", "queueA=[start]  queueB=[goal]"),
          ("loop", "while both queues have cells:"),
          ("pop", "    cell = next from A, then B..."),
          ("for", "    for each neighbor of cell:"),
          ("skip", "        if this side saw it: skip it"),
          ("push", "        add it to this side's queue"),
          ("goal", "        if the OTHER side saw it: MEET")]
WHY = {"pick": "Two BFS searches take turns: A grows from the start, B grows from the goal. Each only needs to cover half the distance.",
       "push": "When one side discovers a cell the other side already found, the two searches have met and the path is joined there. It counts steps, not cost, so mud can fool it."}


@register("Bidir")
def bidirectional(problem, **kw):
    """Bidirectional BFS: needs one known goal state and moves that can be reversed."""
    d, start, goal = problem.describe, problem.start(), problem.goal_state()
    if goal is None:
        st = Step(0, None, None, [], [], 0, "Bidirectional search needs ONE known goal state; this environment has several.")
        return SearchResult("Bidir", [st], None, None, 0, 0, None, "queue", PSEUDO, WHY, False, {"unsupported": True})

    qf, qb = deque([start]), deque([goal])
    pf, pb = {start: None}, {goal: None}
    ef, eb = set(), set()

    def snap(q):
        return [(s, None, "") for s in list(q)[:KEEP]]

    steps = [Step(0, None, None, [(start, "added", "", 0)], snap(qf), len(qf),
                  f"Start: search A begins at {d(start)}, search B begins at {d(goal)}.",
                  lines=("init",), frontier2=snap(qb), frontier2_total=len(qb))]
    meet, turn, max_frontier = None, 0, 2
    while qf and qb and len(steps) < problem.step_limit and meet is None:
        side = turn % 2
        turn += 1
        q, par, oth, ex = (qf, pf, pb, ef) if side == 0 else (qb, pb, pf, eb)
        s = q.popleft()
        ex.add(s)
        examined = []
        for n in problem.neighbors(s):
            if n in par:
                examined.append((n, "skipped", "already discovered", None))
                continue
            par[n] = s
            q.append(n)
            examined.append((n, "added", "back", None))
            if n in oth:
                meet = n
                break
        who = "A (from start)" if side == 0 else "B (from goal)"
        added = [d(n) for n, o, _, _ in examined if o == "added"]
        skipped = [f"{d(n)} (already discovered)" for n, o, _, _ in examined if o == "skipped"]
        text = f"Side {who} picked {d(s)}."
        text += " Added " + ", ".join(added) + "." if added else " Dead end."
        if skipped:
            text += " Skipped " + ", ".join(skipped) + "."
        if meet is not None:
            text += f" The two searches MEET at {d(meet)}!"
        lines = ("loop", "pop", "for") + (("skip",) if skipped else ()) + (("push",) if added else ()) + \
                (("goal",) if meet is not None else ())
        max_frontier = max(max_frontier, len(qf) + len(qb))
        steps.append(Step(len(steps), s, par[s], examined, snap(qf), len(qf), text, meet is not None,
                          side, lines=lines, frontier2=snap(qb), frontier2_total=len(qb)))

    path, cost = None, None
    if meet is not None:
        left, x = [], meet
        while x is not None:
            left.append(x); x = pf[x]
        left.reverse()
        right, x = [], pb[meet]
        while x is not None:
            right.append(x); x = pb[x]
        path = left + right
        cost = sum(problem.cost(a, b) for a, b in zip(path, path[1:]))
    else:
        steps.append(Step(len(steps), None, None, [], [], 0, "A queue ran dry: there is NO path to the goal."))
    return SearchResult("Bidir", steps, path, cost, len(ef) + len(eb), max_frontier, None, "queue",
                        PSEUDO, WHY, meet is None and len(steps) >= problem.step_limit, {})
