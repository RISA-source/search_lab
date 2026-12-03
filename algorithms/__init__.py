from .registry import ALGORITHMS, register
# importing registers them; the order here is the order shown in the UI
from . import bfs, dfs, dls, iddfs, ucs, greedy, astar, wastar, idastar, bidirectional
