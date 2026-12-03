"""Environments as plug-ins. Each spec says how to build a Problem and which options
(shown as buttons / keys) it has. No pygame here, so benchmarks can use it headless."""
from dataclasses import dataclass, field
from typing import Any, Callable, List

from .grid_maze import GENERATORS
from .grid_maze.environment import GridMaze as _G
from .eight_puzzle import EightPuzzle, scramble
from .road_map import make_road_map, RoadMap
from .water_jugs import WaterJugs


@dataclass
class Option:
    name: str
    key: str                 # keyboard letter that cycles it
    values: list
    default: int = 0
    fmt: Callable = str

    def label(self, i):
        return f"{self.name.replace('_', ' ')}: {self.fmt(self.values[i])}"


@dataclass
class EnvSpec:
    name: str
    label: str
    make: Callable           # make(seed, **option_values) -> Problem
    options: List[Option] = field(default_factory=list)


def _grid(seed, size, loops, mud, generator, heuristic, moves):
    return GENERATORS[generator](size, size, seed, loops, mud, heuristic, moves)


ENVIRONMENTS = {
    "grid": EnvSpec("grid", "Grid maze", _grid, [
        Option("size", "z", [8, 12, 16], 1, lambda v: f"{v}x{v}"),
        Option("loops", "b", [0.0, 0.1, 0.25], 1, lambda v: f"{int(v * 100)}%"),
        Option("mud", "m", [0.0, 0.2], 0, lambda v: f"{int(v * 100)}%"),
        Option("generator", "g", list(GENERATORS), 0),
        Option("heuristic", "h", list(_G.HEURISTICS), 0),
        Option("moves", "k", [4, 8], 0, lambda v: f"{v}-way"),
    ]),
    "puzzle": EnvSpec("puzzle", "8-puzzle",
                      lambda seed, scramble_depth, heuristic: EightPuzzle(scramble(seed, scramble_depth), heuristic, seed),
                      [Option("scramble_depth", "b", [6, 10, 14], 1, lambda v: f"{v} moves"),
                       Option("heuristic", "h", list(EightPuzzle.HEURISTICS), 0)]),
    "roadmap": EnvSpec("roadmap", "Road map",
                       lambda seed, cities, links, heuristic: make_road_map(seed, cities, links, heuristic),
                       [Option("cities", "z", [12, 18, 26], 1),
                        Option("links", "b", [2, 3], 0, lambda v: f"{v} nearest"),
                        Option("heuristic", "h", list(RoadMap.HEURISTICS), 0)]),
    "jugs": EnvSpec("jugs", "Water jugs",
                    lambda seed, jugs: WaterJugs(*jugs),
                    [Option("jugs", "z", [(3, 5, 4), (4, 7, 5), (5, 8, 6), (7, 11, 8)], 0,
                            lambda v: f"{v[0]}L+{v[1]}L -> {v[2]}L")]),
}


def defaults(spec):
    return {o.name: o.values[o.default] for o in spec.options}


def resolve_options(spec, overrides):
    """overrides: {"loops": "0.25"} -> {"loops": 0.25, ...other defaults}"""
    vals = defaults(spec)
    by_name = {o.name: o for o in spec.options}
    for k, raw in (overrides or {}).items():
        if k not in by_name:
            raise SystemExit(f"unknown option '{k}' for {spec.name}; choose from {', '.join(by_name)}")
        for v in by_name[k].values:
            norm = lambda x: str(x).replace(" ", "").strip("()")
            same = norm(v) == norm(raw)
            if not same and isinstance(v, (int, float)) and not isinstance(v, bool):
                try:
                    same = float(raw) == v
                except ValueError:
                    pass
            if same:
                vals[k] = v
                break
        else:
            raise SystemExit(f"option {k}={raw} not allowed; choose from {by_name[k].values}")
    return vals
