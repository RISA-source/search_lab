"""Run every algorithm over many seeds and average, so no single lucky maze decides."""
import statistics as st

from algorithms import ALGORITHMS
from analysis.metrics import optimal_cost, compare
from envs.registry import ENVIRONMENTS, resolve_options


def benchmark(env="grid", seeds=range(1, 21), overrides=None, algos=None):
    spec = ENVIRONMENTS[env]
    vals = resolve_options(spec, overrides)
    names = algos or list(ALGORITHMS)
    acc = {n: {"found": 0, "optimal": 0, "expanded": [], "gap": [], "max_frontier": []} for n in names}
    runs = 0
    for seed in seeds:
        problem = spec.make(seed, **vals)
        opt = optimal_cost(problem)
        if opt is None:
            continue                       # unsolvable instance: skip, don't blame anyone
        runs += 1
        results = {n: ALGORITHMS[n](problem) for n in names}
        for row in compare(problem, results, optimal=opt):
            a = acc[row["algorithm"]]
            a["expanded"].append(row["expanded"])
            a["max_frontier"].append(row["max_frontier"])
            if row["found"]:
                a["found"] += 1
                a["gap"].append(row["gap"])
                a["optimal"] += row["optimal"]
    out = {}
    for n, a in acc.items():
        sd = lambda xs: st.pstdev(xs) if len(xs) > 1 else 0.0
        out[n] = {
            "runs": runs,
            "found_rate": a["found"] / runs if runs else 0,
            "optimal_rate": a["optimal"] / runs if runs else 0,
            "expanded_mean": st.mean(a["expanded"]) if a["expanded"] else 0,
            "expanded_sd": sd(a["expanded"]),
            "gap_mean": st.mean(a["gap"]) if a["gap"] else 0,
            "gap_sd": sd(a["gap"]),
            "frontier_mean": st.mean(a["max_frontier"]) if a["max_frontier"] else 0,
        }
    return out


def format_benchmark(stats):
    head = f"{'algo':8}{'found':>7}{'optimal':>9}{'expanded (mean +- sd)':>26}{'gap (mean)':>12}{'max frontier':>14}"
    lines = [head, "-" * len(head)]
    for n, s in stats.items():
        lines.append(f"{n:8}{s['found_rate']:>7.0%}{s['optimal_rate']:>9.0%}"
                     f"{s['expanded_mean']:>16.0f} +- {s['expanded_sd']:<6.0f}{s['gap_mean']:>12.1f}{s['frontier_mean']:>14.1f}")
    return "\n".join(lines)
