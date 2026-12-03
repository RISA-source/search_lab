# Search Lab

[![tests](https://github.com/RISA-source/search_lab/actions/workflows/tests.yml/badge.svg)](https://github.com/RISA-source/search_lab/actions/workflows/tests.yml)

A modular playground for *watching* search algorithms think. Ten algorithms, four environments,
seeded reproducible mazes, a step-by-step player with a different picture for each kind of frontier,
a race mode, and headless benchmarks with charts.

![A* replay](docs/13_replay_astar.gif)

## Quick start

    pip install -r requirements.txt
    python main.py                                  # interactive window

    python main.py --env puzzle --algo "A*"         # other environments: roadmap, jugs
    python main.py --compare --opt loops=0.25       # comparison table (no window needed)
    python main.py --benchmark 30 --chart bench.png # average over 30 seeds
    python main.py --screenshot out.png --step end  # headless image (--race, --labels g|h|f, --explain)
    python main.py --gif replay.gif --algo BFS      # animated replay

Options are set with `--opt name=value` (e.g. `loops=0.25 mud=0.2 size=16 heuristic=euclidean moves=8`)
or with the buttons and letter keys in the window.

## Screenshots

| | |
|---|---|
| ![BFS ripple](docs/01_queue_bfs_ripple.png) **BFS** - queue pipe; cell labels show distance, so the "ripple" is visible | ![DFS stack](docs/02_stack_dfs.png) **DFS** - stack pile; newest cell on top is picked next |
| ![A* explain](docs/03_priority_astar_explain.png) **A\*** - sorted table with g, h and key, plus the "why" text | ![Bidirectional](docs/04_bidirectional.png) **Bidirectional** - two searches, two queues, meeting in the middle |
| ![8-puzzle](docs/05_puzzle_astar.png) **8-puzzle** - same algorithms, a state that is not a place | ![Road map](docs/06_roadmap_astar.png) **Road map** - weighted graph, straight-line heuristic |
| ![Water jugs](docs/07_water_jugs_bfs.png) **Water jugs** - every (A, B) litre pair is a state | ![Race](docs/09_race_finished.png) **Race** - fastest is not the same as best |

![Benchmark](docs/12_benchmark_20_seeds.png)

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

BFS, DFS, UCS, Greedy and A* are literally the same loop; only the frontier changes:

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

## Tests

    pip install -r requirements-dev.txt
    python -m pytest          # 56 tests; also run on every push by GitHub Actions

The `core`, `algorithms`, `envs` and `analysis` packages never import pygame, so benchmarks run anywhere.

## Honest limits

- Frontier snapshots are capped (60 entries per step) and each search records at most `step_limit` steps
  (6000 for the 8-puzzle). Runs that hit the cap are reported as **cut off**, never as "no path".
- Bidirectional BFS counts steps, not cost, and alternates one cell at a time, so it can be off by a step.
- Not included yet: word ladder, keys-and-doors, moving obstacles, beam search, and non-path families
  (hill climbing, minimax).
