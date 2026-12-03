import subprocess
import sys

import pytest

from algorithms import ALGORITHMS
from envs.grid_maze import GENERATORS, GridMaze


def make(seed=9, braid=0.25, mud=0.0, size=10, gen="backtracker"):
    return GENERATORS[gen](size, size, seed, braid, mud)


def test_same_seed_same_maze_different_seed_differs():
    assert make(5).grid == make(5).grid
    assert make(5).grid != make(6).grid


def test_mud_does_not_change_layout():
    assert make(5, mud=0.3).grid == make(5, mud=0.0).grid


@pytest.mark.parametrize("seed", range(1, 8))
def test_optimal_algorithms_agree(seed):
    p = make(seed)
    r = {n: fn(p) for n, fn in ALGORITHMS.items()}
    assert r["BFS"].cost == r["UCS"].cost == r["A*"].cost
    assert r["DFS"].cost >= r["BFS"].cost and r["Greedy"].cost >= r["BFS"].cost
    assert r["A*"].expanded <= r["UCS"].expanded


@pytest.mark.parametrize("seed", range(1, 8))
def test_mud_ucs_and_astar_beat_bfs_on_cost(seed):
    p = make(seed, mud=0.25)
    r = {n: fn(p) for n, fn in ALGORITHMS.items()}
    assert r["UCS"].cost == r["A*"].cost <= r["BFS"].cost


def test_path_is_valid_walk():
    p = make(3)
    for fn in ALGORITHMS.values():
        path = fn(p).path
        assert path is not None
        assert path[0] == p.start() and p.is_goal(path[-1])
        assert all(b in p.neighbors(a) for a, b in zip(path, path[1:]))


def test_no_solution_reports_empty_frontier():
    grid = [[0, 1, 0]]
    p = GridMaze(grid, (0, 0), (0, 2))
    for fn in ALGORITHMS.values():
        r = fn(p)
        assert r.path is None and "NO path" in r.steps[-1].caption


def test_steps_replayable():
    r = ALGORITHMS["BFS"](make(2))
    assert [s.index for s in r.steps] == list(range(len(r.steps)))
    assert r.steps[-1].is_goal


def test_core_and_algorithms_never_import_pygame():
    code = "import sys, core, algorithms, analysis, analysis.benchmark, envs.registry; assert 'pygame' not in sys.modules"
    assert subprocess.run([sys.executable, "-c", code]).returncode == 0
