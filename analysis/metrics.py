"""Headless comparison of every registered algorithm on one problem."""
import heapq
import itertools

from algorithms import ALGORITHMS


def optimal_cost(problem, cap=300000):
    """Reference answer: plain Dijkstra, no step recording (memory-light). None if unreachable."""
    start = problem.start()
    best, tie = {start: 0}, itertools.count()
    heap, done = [(0, 0, start)], set()
    while heap and len(done) < cap:
        c, _, s = heapq.heappop(heap)
        if s in done:
            continue
        done.add(s)
        if problem.is_goal(s):
            return c
        for n in problem.neighbors(s):
            nc = c + problem.cost(s, n)
            if n not in best or nc < best[n]:
                best[n] = nc
                heapq.heappush(heap, (nc, next(tie), n))
    return None


def compare(problem, results=None, optimal=None, **kw):
    results = results or {n: fn(problem, **kw) for n, fn in ALGORITHMS.items()}
    if optimal is None:
        optimal = optimal_cost(problem)
    rows = []
    for name, r in results.items():
        rows.append({
            "algorithm": name,
            "found": bool(r.path),
            "path_len": len(r.path) - 1 if r.path else None,
            "cost": r.cost,
            "gap": round(r.cost - optimal, 2) if (r.path and optimal is not None) else None,
            "expanded": r.expanded,
            "max_frontier": r.max_frontier,
            "optimal": bool(r.path) and optimal is not None and abs(r.cost - optimal) < 1e-9,
            "cut_off": r.truncated,
        })
    return rows


def format_table(rows):
    head = f"{'algo':8}{'found':7}{'len':>5}{'cost':>7}{'gap':>6}{'expanded':>10}{'max front':>11}  optimal"
    lines = [head, "-" * len(head)]
    f = lambda v: "-" if v is None else str(v)
    for r in rows:
        opt = "yes" if r["optimal"] else ("cut off" if r["cut_off"] else "no")
        lines.append(f"{r['algorithm']:8}{str(r['found']):7}{f(r['path_len']):>5}{f(r['cost']):>7}"
                     f"{f(r['gap']):>6}{r['expanded']:>10}{r['max_frontier']:>11}  {opt}")
    return "\n".join(lines)
