"""Turns 'step i of a result' into a plain snapshot a renderer can draw."""
from dataclasses import dataclass, field


@dataclass
class View:
    explored: set = field(default_factory=set)
    edges: list = field(default_factory=list)   # (parent, child): the search tree
    picked: object = None
    added: set = field(default_factory=set)
    skipped: set = field(default_factory=set)
    frontier: set = field(default_factory=set)
    path: list = None                           # only set on the final step


def build_view(result, i):
    steps = result.steps
    v = View()
    for st in steps[1:i + 1]:
        v.explored.add(st.picked)
        if st.parent is not None:
            v.edges.append((st.parent, st.picked))
    cur = steps[i]
    v.picked = cur.picked
    v.added = {s for s, o, _ in cur.examined if o == "added"}
    v.skipped = {s for s, o, _ in cur.examined if o == "skipped"}
    v.frontier = {s for s, _ in cur.frontier}
    if i == len(steps) - 1 and result.path:
        v.path = result.path
    return v
