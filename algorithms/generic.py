"""ONE search loop. Algorithms differ only in: frontier type, priority function, add rule.

rule (what happens when we look at a neighbor):
  "seen"  - never add a cell that was already discovered              (BFS, Greedy)
  "stack" - add any cell not yet explored; the newest copy wins        (DFS)
  "best"  - add if this route is cheaper than any known; a cheaper
            route to an explored cell re-opens it                      (UCS, A*, IDA*)
  "depth" - like "best" but compares depth instead of cost             (DLS, IDDFS)

priority_fn(g, h, depth) -> key for priority frontiers.
depth_limit / f_limit cut the search off (used by the iterative algorithms).
"""
from core.step import Step, SearchResult
from core.util import num

KEEP = 60  # entries of the frontier stored per step (memory guard)


def generic_search(problem, name, frontier, priority_fn=None, rule="seen", key_label=None,
                   pseudo=None, why=None, depth_limit=None, f_limit=None,
                   step_limit=None, start_caption=None):
    step_limit = step_limit or problem.step_limit
    d = problem.describe
    start = problem.start()
    g, depth, parent = {start: 0}, {start: 0}, {start: None}
    explored, seen = set(), {start}
    cut, next_f = False, None

    def prio(s):
        return priority_fn(g[s], problem.heuristic(s), depth[s]) if priority_fn else 0

    def snapshot():
        out, used, live = [], set(), 0
        for s, k in frontier.ordered():
            if s in explored:
                flag = "stale"
            elif s in used:
                flag = "dup"
            else:
                used.add(s)
                flag, live = "", live + 1
            if len(out) < KEEP:
                out.append((s, k, flag))
        return out, live

    frontier.push(start, prio(start))
    snap, live = snapshot()
    steps = [Step(0, None, None, [(start, "added", "", 0)], snap, live,
                  start_caption or f"Start: put {d(start)} into the frontier.", lines=("init",))]
    max_frontier, expansions, goal, truncated = live, 0, None, False

    while len(frontier):
        if len(steps) >= step_limit:
            truncated = True
            break
        s = frontier.pop()
        if s in explored:          # stale duplicate of something already expanded
            continue
        explored.add(s)
        expansions += 1

        if problem.is_goal(s):
            snap, live = snapshot()
            steps.append(Step(len(steps), s, parent[s], [], snap, live,
                              f"Picked {d(s)}: it's the GOAL! Total cost {num(g[s])}.", True,
                              lines=("loop", "pop", "goal"), picked_g=g[s]))
            goal = s
            break

        examined = []
        for n in problem.neighbors(s):
            ng, nd = g[s] + problem.cost(s, n), depth[s] + 1
            if depth_limit is not None and nd > depth_limit:
                examined.append((n, "skipped", "depth limit", None)); cut = True; continue
            if f_limit is not None and ng + problem.heuristic(n) > f_limit:
                fv = ng + problem.heuristic(n)
                next_f = fv if next_f is None else min(next_f, fv)
                examined.append((n, "skipped", "over the f limit", None)); continue
            if rule == "seen" and n in seen:
                examined.append((n, "skipped", "already explored" if n in explored else "already in frontier", None))
                continue
            if rule == "stack" and n in explored:
                examined.append((n, "skipped", "already explored", None)); continue
            if rule == "best":
                if n in g and ng >= g[n]:
                    examined.append((n, "skipped", "already explored" if n in explored else "cheaper way known", None))
                    continue
                explored.discard(n)    # a cheaper route re-opens an explored cell
            if rule == "depth":
                if n in depth and nd >= depth[n]:
                    examined.append((n, "skipped", "already reached as shallow", None)); continue
                explored.discard(n)
            g[n], depth[n], parent[n] = ng, nd, s
            seen.add(n)
            frontier.push(n, prio(n))
            examined.append((n, "added", "", ng))

        snap, live = snapshot()
        max_frontier = max(max_frontier, live)
        pos, k = {}, 0
        for st_, key, flag in snap:
            if flag == "":
                pos[st_] = (k, key); k += 1
        for i, (n, outcome, detail, gv) in enumerate(examined):
            if outcome == "added":
                idx, key = pos.get(n, (None, None))
                where = ("deeper in the list" if idx is None else
                         frontier.front_name if idx == 0 else
                         frontier.back_name if idx == live - 1 else f"slot {idx + 1}")
                if key_label and key is not None:
                    where += f" ({key_label}={num(key)})"
                examined[i] = (n, "added", where, gv)

        added = [f"{d(n)} -> {w}" for n, o, w, _ in examined if o == "added"]
        skipped = [f"{d(n)} ({w})" for n, o, w, _ in examined if o == "skipped"]
        text = f"Picked {d(s)} (cost so far {num(g[s])})."
        text += " Added " + ", ".join(added) + "." if added else " Dead end: nothing new to add."
        if skipped:
            text += " Skipped " + ", ".join(skipped) + "."
        lines = ("loop", "pop", "for") + (("skip",) if skipped else ()) + (("push",) if added else ())
        steps.append(Step(len(steps), s, parent[s], examined, snap, live, text, lines=lines, picked_g=g[s]))

    path, cost = None, None
    if goal is not None:
        path, node = [], goal
        while node is not None:
            path.append(node); node = parent[node]
        path.reverse()
        cost = g[goal]
    elif truncated:
        steps.append(Step(len(steps), None, None, [], snap, live,
                          f"Stopped after {len(steps)} steps (recording limit): search cut off, NOT finished.", lines=("loop",)))
    else:
        msg = ("Frontier is empty, but cells were cut off by the limit, so a path may exist deeper."
               if (cut or next_f is not None) else "Frontier is empty: there is NO path to the goal.")
        steps.append(Step(len(steps), None, None, [], [], 0, msg, lines=("loop",)))
    return SearchResult(name, steps, path, cost, expansions, max_frontier, key_label, frontier.kind,
                        pseudo or [], why or {}, truncated, {"cut": cut, "next_f": next_f})
