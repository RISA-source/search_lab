"""Headless comparison of every registered algorithm on one problem."""
from algorithms import ALGORITHMS


def compare(problem, results=None):
    results = results or {n: fn(problem) for n, fn in ALGORITHMS.items()}
    costs = [r.cost for r in results.values() if r.path]
    best = min(costs) if costs else None
    rows = []
    for name, r in results.items():
        rows.append({
            "algorithm": name,
            "found": bool(r.path),
            "path_len": len(r.path) - 1 if r.path else None,
            "cost": r.cost,
            "gap": (r.cost - best) if r.path else None,
            "expanded": r.expanded,
            "max_frontier": r.max_frontier,
            "optimal": bool(r.path) and r.cost == best,
        })
    return rows


def format_table(rows):
    head = f"{'algo':8}{'found':7}{'len':>5}{'cost':>6}{'gap':>5}{'expanded':>10}{'max front':>11}  optimal"
    lines = [head, "-" * len(head)]
    for r in rows:
        f = lambda v: "-" if v is None else str(v)
        lines.append(f"{r['algorithm']:8}{str(r['found']):7}{f(r['path_len']):>5}{f(r['cost']):>6}"
                     f"{f(r['gap']):>5}{r['expanded']:>10}{r['max_frontier']:>11}  {'yes' if r['optimal'] else 'no'}")
    return "\n".join(lines)
