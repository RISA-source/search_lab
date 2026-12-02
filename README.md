# Search Lab

A modular playground for watching search algorithms think: BFS, DFS, UCS, Greedy and A*
on seeded, reproducible mazes, with a step-by-step player for learning.

## Run

    pip install pygame
    python main.py                       # interactive window
    python main.py --compare --seed 9    # headless comparison table
    python main.py --screenshot out.png --algo "A*" --step end   # headless image

Keys: `Left/Right` step, `Space` play/pause, `Up/Down` speed, `Home/End`, `1-5` algorithm,
`N/P` next/previous seed, `B` loops (0/10/25%), `M` mud on/off, `G` generator.

## How it fits together

    core/        Problem interface, Step record, 3 frontiers, View   (no pygame)
    algorithms/  one generic search loop + tiny files per algorithm (no pygame)
    envs/        grid_maze: environment, seeded generators, renderer
    ui/          step player: controls, frontier panel, captions
    analysis/    headless metrics (charts with matplotlib come later)

BFS, DFS, UCS, Greedy and A* are the same loop; only the frontier changes:

| Algorithm | Frontier        | Ordered by |
|-----------|-----------------|------------|
| BFS       | queue           | arrival    |
| DFS       | stack           | newest     |
| UCS       | priority queue  | g          |
| Greedy    | priority queue  | h          |
| A*        | priority queue  | g + h      |

## Add things

- **Algorithm:** new file in `algorithms/`, decorate with `@register("Name")`, import it in `algorithms/__init__.py`.
- **Generator:** add a function `(rows, cols, seed, braid, mud) -> GridMaze` to `GENERATORS`.
- **Environment:** subclass `core.Problem` (start, is_goal, neighbors, cost, heuristic), add a renderer.

## Test

    python -m pytest
