"""Turns 'step i of a result' into a plain snapshot a renderer can draw."""
from dataclasses import dataclass, field


@dataclass
class View:
    explored: set = field(default_factory=set)
    edges: list = field(default_factory=list)    # (parent, child): the search tree
    picked: object = None
    added: set = field(default_factory=set)
    skipped: set = field(default_factory=set)
    frontier: set = field(default_factory=set)
    path: list = None                            # only set on the final step
    g: dict = field(default_factory=dict)        # cost-so-far of cells seen so far
    explored2: set = field(default_factory=set)  # backward search (bidirectional)
    edges2: list = field(default_factory=list)
    frontier2: set = field(default_factory=set)
    picked2: object = None


def build_view(result, i):
    v = View()
    steps = result.steps
    for st in steps[:i + 1]:
        if st.reset:
            v.explored, v.edges, v.g = set(), [], {}
            v.explored2, v.edges2 = set(), []
        if st.picked is not None:
            if st.side == 0:
                v.explored.add(st.picked)
                if st.parent is not None:
                    v.edges.append((st.parent, st.picked))
            else:
                v.explored2.add(st.picked)
                if st.parent is not None:
                    v.edges2.append((st.parent, st.picked))
            if st.picked_g is not None:
                v.g[st.picked] = st.picked_g
        for n, outcome, _, gv in st.examined:
            if outcome == "added" and gv is not None:
                v.g[n] = gv
    cur = steps[i]
    if cur.side == 0:
        v.picked = cur.picked
    else:
        v.picked2 = cur.picked
    v.added = {s for s, o, _, _ in cur.examined if o == "added"}
    v.skipped = {s for s, o, _, _ in cur.examined if o == "skipped"}
    v.frontier = {s for s, _, f in cur.frontier if f == ""}
    v.frontier2 = {s for s, _, f in cur.frontier2 if f == ""}
    if i == len(steps) - 1 and result.path:
        v.path = result.path
    return v
