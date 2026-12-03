from .grid import GridRenderer
from .puzzle import PuzzleRenderer
from .graph import GraphRenderer
from .lattice import LatticeRenderer

RENDERERS = {"grid": GridRenderer, "puzzle": PuzzleRenderer, "roadmap": GraphRenderer, "jugs": LatticeRenderer}
