"""Search Lab entry point.

  python main.py                                     interactive window
  python main.py --env puzzle --algo "A*"            another environment
  python main.py --compare --opt loops=0.25          headless table (no pygame needed)
  python main.py --compare --chart table.png         ...plus a matplotlib chart
  python main.py --benchmark 30 --chart bench.png    average over 30 seeds
  python main.py --screenshot out.png --step end     headless image
  python main.py --gif replay.gif --algo BFS         animated replay
"""
import argparse
import os


def parse():
    p = argparse.ArgumentParser(description="Search algorithm visualizer")
    p.add_argument("--env", default="grid", help="grid | puzzle | roadmap | jugs")
    p.add_argument("--opt", action="append", default=[], metavar="NAME=VALUE",
                   help="environment option, e.g. loops=0.25 mud=0.2 size=16 heuristic=euclidean moves=8")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--algo", default="BFS")
    p.add_argument("--algos", help="comma list to restrict compare/benchmark, e.g. BFS,A*,Bidir")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--benchmark", type=int, metavar="N")
    p.add_argument("--chart", metavar="FILE")
    p.add_argument("--screenshot", metavar="FILE")
    p.add_argument("--gif", metavar="FILE")
    p.add_argument("--step", default="end", help="step number or 'end' (for --screenshot)")
    p.add_argument("--race", action="store_true")
    p.add_argument("--labels", default="off", choices=["off", "g", "h", "f"])
    p.add_argument("--simple", action="store_true", help="simple view (hide stale/duplicate entries)")
    p.add_argument("--explain", action="store_true")
    p.add_argument("--load", metavar="FILE", help="load a saved grid maze")
    return p.parse_args()


def main():
    a = parse()
    overrides = dict(o.split("=", 1) for o in a.opt)
    names = [n.strip() for n in a.algos.split(",")] if a.algos else None

    if a.benchmark:
        from analysis.benchmark import benchmark, format_benchmark
        stats = benchmark(a.env, range(1, a.benchmark + 1), overrides, names)
        print(f"benchmark: env={a.env} seeds=1..{a.benchmark} {overrides}")
        print(format_benchmark(stats))
        if a.chart:
            from analysis.charts import chart_benchmark
            chart_benchmark(stats, a.chart, f"{a.env} {overrides}")
            print("saved", a.chart)
        return

    if a.compare:
        from algorithms import ALGORITHMS
        from analysis import compare, format_table
        from envs.registry import ENVIRONMENTS, resolve_options
        spec = ENVIRONMENTS[a.env]
        problem = spec.make(a.seed, **resolve_options(spec, overrides))
        results = {n: ALGORITHMS[n](problem) for n in (names or ALGORITHMS)}
        rows = compare(problem, results)
        print(f"{a.env} seed={a.seed} {overrides}")
        print(format_table(rows))
        if a.chart:
            from analysis.charts import chart_single
            chart_single(rows, a.chart, f"{a.env} seed {a.seed}")
            print("saved", a.chart)
        return

    from ui.player import Player
    player = Player(a.env, a.seed, a.algo, overrides, labels=a.labels, detailed=not a.simple, race=a.race)
    player.explain = a.explain
    if a.load:
        player.load(a.load)
    if a.screenshot:
        import pygame
        player.index = player._last() if a.step == "end" else min(int(a.step), player._last())
        surf = pygame.Surface(player.window_size())
        player.draw(surf, blink=True)
        pygame.image.save(surf, a.screenshot)
        print("saved", a.screenshot)
    elif a.gif:
        from analysis.replay import export_gif
        export_gif(player, a.gif)
        print("saved", a.gif)
    else:
        player.run()


if __name__ == "__main__":
    main()
