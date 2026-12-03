# Search Lab

A modular playground for *watching* search algorithms think. Ten algorithms, four environments,
seeded reproducible mazes, a step-by-step player with a different picture for each kind of
frontier, a race mode, and headless benchmarks with charts.

    pip install pygame matplotlib pillow
    python main.py                                  # interactive window
    python main.py --env puzzle --algo "A*"         # 8-puzzle  (also: roadmap, jugs)
    python main.py --compare --opt loops=0.25       # table, no window needed
    python main.py --benchmark 30 --chart bench.png # average over 30 seeds
    python main.py --screenshot out.png --step end  # headless image  (--race, --labels g|h|f, --explain)
    python main.py --gif replay.gif --algo BFS      # animated replay
    python -m pytest                                # 100+ checks

Options are set with `--opt name=value` (e.g. `loops=0.25 mud=0.2 size=16 heuristic=euclidean moves=8`)
or with the buttons / letter keys in the window.

## What you can see

| Idea | Where |
|---|---|
| Frontier as a **queue pipe** (BFS), **stack pile** (DFS, DLS, IDDFS, IDA*), **sorted table with g, h, key** (UCS, Greedy, A*, WA*), **two queues** (Bidir) | side panel |
| Stale and duplicate frontier entries (Detail view) | side panel, greyed |
| **Pseudo-code** with the lines that ran this step lit up | right column |
| BFS "ripple" / A* f-values / heuristic landscape | `L` cycles cell labels: g, h, f |
| Plain-English *why* for every step | `X` (Explain) |
| Fastest is not best: finishing order **and** optimality | `R` (Race) |
| A bad (overestimating) heuristic making A* lose optimality | option `heuristic` |
| Why UCS beats BFS | option `mud` |

## Layout

    core/        Problem interface, Step record, 3 frontiers, View           (no pygame)
    algorithms/  ONE generic loop + a few lines per algorithm, registry      (no pygame)
    envs/        grid_maze, eight_puzzle, road_map, water_jugs + registry    (no pygame)
    analysis/    metrics, benchmark, matplotlib charts, GIF export
    ui/          player, per-type frontier views, one renderer per environment
    tests/

BFS, DFS, UCS, Greedy and A* are literally the same loop:

| Algorithm | Frontier | Ordered by |
|---|---|---|
| BFS | queue | arrival |
| DFS | stack | newest first |
| UCS | priority queue | g |
| Greedy | priority queue | h |
| A* / WA* | priority queue | g + h  /  g + 2h |

DLS, IDDFS and IDA* re-run that loop with a growing limit; Bidirectional BFS is a separate small file.

## Extend it

- **Algorithm:** one file in `algorithms/`, decorate with `@register("Name")`, add it to `algorithms/__init__.py`.
- **Environment:** subclass `core.Problem` (start, is_goal, neighbors, cost, heuristic, goal_state), add an
  `EnvSpec` in `envs/registry.py` and a renderer in `ui/renderers/`. All ten algorithms work immediately.
- **Maze generator:** add a function to `envs/grid_maze/generators.py::GENERATORS`.

## Honest limits

- Frontier snapshots are capped (60 entries per step) and each search records at most `step_limit` steps
  (6000 for the 8-puzzle). Runs that hit the cap are reported as **cut off**, never as "no path".
- Bidirectional BFS counts steps, not cost, and alternates one cell at a time, so it can be off by a step.
- Not included yet: word ladder, keys-and-doors, moving obstacles, beam search, and non-path families
  (hill climbing, minimax).
