import pygame

from core.problem import Problem
from ui.theme import C


class PuzzleRenderer:
    """Draws 3x3 boards: start, goal, the board being expanded, and what waits in the frontier."""
    editable = False

    def __init__(self, problem, max_px):
        self.width = self.height = max_px
        self.k = max_px / 620.0
        self._fonts = {}

    def _font(self, size):
        size = max(8, int(size))
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def _label(self, surf, text, x, y, size=24, color=None, center=False):
        t = self._font(size * self.k).render(text, True, color or C["dim"])
        surf.blit(t, t.get_rect(midtop=(x, y)) if center else (x, y))

    def _board(self, surf, x, y, tile, state, goal, outline=None):
        for i, v in enumerate(state):
            r = pygame.Rect(x + (i % 3) * tile, y + (i // 3) * tile, tile - 2, tile - 2)
            if v == 0:
                pygame.draw.rect(surf, C["wall"], r)
            else:
                pygame.draw.rect(surf, C["explored"] if goal[i] == v else C["open"], r)
                t = self._font(tile * 0.62).render(str(v), True, C["ink"])
                surf.blit(t, t.get_rect(center=r.center))
        if outline:
            pygame.draw.rect(surf, outline, (x - 3, y - 3, 3 * tile + 4, 3 * tile + 4), 3)

    def draw(self, surf, origin, problem, view, blink=True, font=None, labels="off", tree=True, step=None):
        k, ox, oy = self.k, origin[0], origin[1]
        goal = problem.goal_state()
        W = self.width
        pygame.draw.rect(surf, C["panel"], (ox, oy, self.width, self.height))
        self._label(surf, "START", ox + 10 * k, oy + 6 * k)
        self._board(surf, ox + 10 * k, oy + 30 * k, int(40 * k), problem.start(), goal)
        self._label(surf, "GOAL", ox + W - 130 * k, oy + 6 * k)
        self._board(surf, ox + W - 130 * k, oy + 30 * k, int(40 * k), goal, goal)

        cur = view.picked if view.picked is not None else (view.picked2 or problem.start())
        self._label(surf, "BOARD BEING EXPANDED", ox + W / 2, oy + 150 * k, 26, C["picked"], True)
        big = int(82 * k)
        self._board(surf, ox + (W - 3 * big) / 2, oy + 180 * k, big, cur, goal, C["picked"])
        self._label(surf, f"h = {num_str(problem.heuristic(cur))}  ({problem.heuristic_name})",
                    ox + W / 2, oy + 180 * k + 3 * big + 10 * k, 24, C["text"], True)

        by = oy + 505 * k
        if view.path:
            self._label(surf, f"SOLUTION: {len(view.path) - 1} slides", ox + 10 * k, by - 24 * k, 24, C["path"])
            boards = [(s, None) for s in view.path]
        else:
            self._label(surf, "WAITING IN THE FRONTIER (next pick first)", ox + 10 * k, by - 24 * k)
            boards = [(s, C["added"] if s in view.added else None) for s, _, f in (step.frontier if step else []) if f == ""]
        tile = int(18 * k)
        for i, (s, outline) in enumerate(boards[:18]):
            self._board(surf, ox + 10 * k + (i % 9) * 62 * k, by + (i // 9) * 66 * k, tile, s, goal, outline)


def num_str(x):
    from core.util import num
    return num(x)
