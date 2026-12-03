import os

import pygame
import pytest

from algorithms import ALGORITHMS
from analysis.metrics import optimal_cost
from core.view import build_view
from envs.registry import ENVIRONMENTS, defaults
from ui.player import Player, MARGIN, WIN

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
UNIT_COST_ENVS = ("puzzle", "jugs")


def make(env, seed=3, **over):
    spec = ENVIRONMENTS[env]
    vals = defaults(spec)
    vals.update(over)
    return spec.make(seed, **vals)


@pytest.mark.parametrize("env", list(ENVIRONMENTS))
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_every_algorithm_runs_on_every_environment(env, seed):
    p = make(env, seed)
    opt = optimal_cost(p)
    for name, fn in ALGORITHMS.items():
        r = fn(p)
        used = {k for st in r.steps for k in st.lines}
        assert used <= {k for k, _ in r.pseudo} or r.info.get("unsupported"), name
        if r.path:
            assert r.path[0] == p.start() and p.is_goal(r.path[-1])
            assert all(b in p.neighbors(a) for a, b in zip(r.path, r.path[1:]))
            assert r.cost >= opt - 1e-9
    assert abs(ALGORITHMS["A*"](p).cost - opt) < 1e-9      # admissible heuristic => optimal
    assert abs(ALGORITHMS["UCS"](p).cost - opt) < 1e-9
    assert abs(ALGORITHMS["IDA*"](p).cost - opt) < 1e-9


@pytest.mark.parametrize("env", UNIT_COST_ENVS)
def test_iddfs_optimal_when_all_moves_cost_the_same(env):
    p = make(env, 2)
    assert ALGORITHMS["IDDFS"](p).cost == optimal_cost(p)


def test_overestimating_heuristic_can_lose_optimality():
    worse = 0
    for seed in range(1, 12):
        p = make("grid", seed, loops=0.25, heuristic="overestimate")
        r = ALGORITHMS["A*"](p)
        assert r.cost >= optimal_cost(p)
        worse += r.cost > optimal_cost(p)
    assert worse > 0


def test_euclidean_and_8way_stay_optimal():
    for seed in (1, 2, 3):
        p = make("grid", seed, heuristic="euclidean", moves=8, mud=0.2)
        assert abs(ALGORITHMS["A*"](p).cost - optimal_cost(p)) < 1e-9


def test_dls_small_limit_fails_and_says_why():
    r = ALGORITHMS["DLS"](make("grid", 9, loops=0.25), limit=5)
    assert r.path is None and "limit" in r.steps[-1].caption


def test_bidirectional_needs_a_single_goal():
    r = ALGORITHMS["Bidir"](make("jugs"))
    assert r.path is None and r.info.get("unsupported")
    assert ALGORITHMS["Bidir"](make("grid", 3)).path


def test_big_state_space_is_cut_off_not_crashed():
    r = ALGORITHMS["DFS"](make("puzzle", 3, scramble_depth=14))
    assert r.truncated and r.path is None and len(r.steps) <= make("puzzle").step_limit + 2


def test_snapshots_are_capped():
    r = ALGORITHMS["BFS"](make("puzzle", 3, scramble_depth=14))
    assert max(len(s.frontier) for s in r.steps) <= 60 and r.max_frontier > 60


def test_stale_and_duplicate_entries_are_flagged():
    r = ALGORITHMS["DFS"](make("grid", 9, loops=0.25))
    flags = {f for s in r.steps for _, _, f in s.frontier}
    assert "dup" in flags


def test_iterative_rounds_wipe_the_picture():
    r = ALGORITHMS["IDDFS"](make("grid", 3, size=8))
    resets = [i for i, s in enumerate(r.steps) if s.reset]
    assert len(resets) > 3
    v = build_view(r, resets[2])
    assert len(v.explored) == 0 and len(v.edges) == 0


def test_view_g_matches_result_cost():
    r = ALGORITHMS["UCS"](make("grid", 3, mud=0.2))
    v = build_view(r, len(r.steps) - 1)
    assert v.g[r.path[-1]] == r.cost


@pytest.mark.parametrize("env", list(ENVIRONMENTS))
@pytest.mark.parametrize("race", [False, True])
def test_every_environment_renders(env, race):
    p = Player(env, seed=2, race=race, labels="f")
    surf = pygame.Surface(WIN)
    for idx in (0, 7, p._last()):
        p.index = idx
        p.draw(surf)
    p.explain = True
    p.draw(surf)


def test_keys_and_buttons_drive_the_player():
    p = Player("grid", seed=9, opts={"loops": "0.25"})
    p.handle_key(pygame.K_RIGHT); p.handle_key(pygame.K_RIGHT); p.handle_key(pygame.K_LEFT)
    assert p.index == 1
    p.handle_key(pygame.K_3); assert p.algo == "DLS" and p.index == 0
    p.handle_key(pygame.K_LEFTBRACKET); assert p.limit == 50
    p.handle_key(pygame.K_0); assert p.algo == "Bidir"
    p.handle_key(pygame.K_e); assert p.env == "puzzle"
    p.handle_key(pygame.K_e); p.handle_key(pygame.K_e); p.handle_key(pygame.K_e); assert p.env == "grid"
    p.handle_key(pygame.K_n); assert p.seed == 10
    p.handle_key(pygame.K_m); assert p.opt_idx["mud"] == 1
    surf = pygame.Surface(WIN); p.draw(surf)           # buttons register their click areas
    rect, action = next((r, a) for r, a in p._clicks if r.width > 0)
    p.mouse_down(rect.center)                          # clicking a button runs its action


def test_mouse_painting_and_dragging_recompute():
    p = Player("grid", seed=4, opts={"size": "8"})
    cs = p.renderer.cell
    pos = lambda s: (MARGIN + s[1] * cs + 2, MARGIN + s[0] * cs + 2)
    wall = next((r, c) for r in range(1, 14) for c in range(1, 14) if p.problem.grid[r][c] == 1)
    p.mouse_down(pos(wall))
    assert p.editing and p.problem.grid[wall[0]][wall[1]] == 0     # erased the wall
    p.mouse_up()
    assert not p.editing and p.custom and p.index == 0
    old_start = p.problem.start()
    p.mouse_down(pos(old_start)); p.mouse_move(pos((1, 3))); p.mouse_up()
    assert p.problem.start() == (1, 3) or p.problem.grid[1][3] == 1
    p.act_option("heuristic")                                      # keeps the hand-drawn maze
    assert p.custom


def test_save_and_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    p = Player("grid", seed=4, opts={"size": "8"})
    p.problem.set_wall((3, 3), p.problem.grid[3][3] == 0)
    grid = [row[:] for row in p.problem.grid]
    p.save()
    q = Player("grid", seed=99, opts={"size": "8"})
    q.load()
    assert q.problem.grid == grid and q.custom


def test_gif_export(tmp_path):
    from analysis.replay import export_gif
    p = Player("grid", seed=4, opts={"size": "8"}, algo="A*")
    out = tmp_path / "r.gif"
    export_gif(p, str(out), frames=6, scale=0.3)
    assert out.stat().st_size > 1000


def test_benchmark_runs():
    from analysis.benchmark import benchmark
    s = benchmark("grid", range(1, 4), {"size": "8"}, ["BFS", "A*", "DFS"])
    assert s["BFS"]["optimal_rate"] == 1 and s["A*"]["expanded_mean"] <= s["BFS"]["expanded_mean"]
