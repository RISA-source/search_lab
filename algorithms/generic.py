"""ONE search loop. Algorithms differ only in: frontier type, priority function, add rule.

add_rule:
  "seen"  - never add a state that was already discovered (BFS, Greedy)
  "stack" - always add unexplored neighbors; newest copy wins (DFS)
  "best"  - add if this route to the state is cheaper than any known (UCS, A*)
"""
from core.step import Step, SearchResult


def generic_search(problem, name, frontier, priority_fn=None, add_rule="seen", key_label=None):
    d = problem.describe
    start = problem.start()
    g, parent = {start: 0}, {start: None}
    explored, seen = set(), {start}

    def prio(s):
        return priority_fn(g[s], problem.heuristic(s)) if priority_fn else 0

    def snapshot():
        out, used = [], set()
        for s, k in frontier.ordered():
            if s not in explored and s not in used:
                used.add(s)
                out.append((s, k))
        return out

    frontier.push(start, prio(start))
    snap = snapshot()
    steps = [Step(0, None, None, [], snap, f"Start: put {d(start)} into the frontier.")]
    max_frontier = len(snap)
    goal = None

    while len(frontier):
        s = frontier.pop()
        if s in explored:          # stale duplicate of something already expanded
            continue
        explored.add(s)

        if problem.is_goal(s):
            snap = snapshot()
            steps.append(Step(len(steps), s, parent[s], [], snap,
                              f"Picked {d(s)}: it's the GOAL! Total cost {g[s]}.", True))
            goal = s
            break

        examined = []
        for n in problem.neighbors(s):
            ng = g[s] + problem.cost(s, n)
            if n in explored:
                examined.append((n, "skipped", "already explored"))
                continue
            if add_rule == "seen" and n in seen:
                examined.append((n, "skipped", "already in frontier"))
                continue
            if add_rule == "best" and n in g and ng >= g[n]:
                examined.append((n, "skipped", "already have a cheaper way"))
                continue
            g[n], parent[n] = ng, s
            seen.add(n)
            frontier.push(n, prio(n))
            examined.append((n, "added", ""))

        snap = snapshot()
        max_frontier = max(max_frontier, len(snap))
        pos = {st: (i, k) for i, (st, k) in enumerate(snap)}
        last = len(snap) - 1
        for i, (n, outcome, detail) in enumerate(examined):
            if outcome == "added":
                idx, key = pos[n]
                where = (frontier.front_name if idx == 0 else
                         frontier.back_name if idx == last else f"slot {idx + 1}")
                if key_label:
                    where += f" ({key_label}={key})"
                examined[i] = (n, "added", where)

        added = [f"{d(n)} -> {w}" for n, o, w in examined if o == "added"]
        skipped = [f"{d(n)} ({w})" for n, o, w in examined if o == "skipped"]
        text = f"Picked {d(s)} (cost so far {g[s]})."
        text += " Added " + ", ".join(added) + "." if added else " Dead end: nothing new to add."
        if skipped:
            text += " Skipped " + ", ".join(skipped) + "."
        steps.append(Step(len(steps), s, parent[s], examined, snap, text))

    path, cost = None, None
    if goal is not None:
        path, node = [], goal
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        cost = g[goal]
    else:
        steps.append(Step(len(steps), None, None, [], [], "Frontier is empty: there is NO path to the goal."))
    return SearchResult(name, steps, path, cost, len(explored), max_frontier, key_label)
