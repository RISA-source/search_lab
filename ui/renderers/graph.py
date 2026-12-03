import math

import pygame

from core.util import num
from ui.theme import C, state_color


class GraphRenderer:
    """Cities and roads."""
    editable = False

    def __init__(self, problem, max_px):
        self.width = self.height = max_px
        self.r = max(5, int(max_px / 32))
        self._fonts = {}

    def _font(self, size):
        size = max(8, int(size))
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def at(self, problem, origin, i):
        m = int(self.width * 0.07)
        x, y = problem.pos[i]
        return (int(origin[0] + m + x * (self.width - 2 * m)), int(origin[1] + m + y * (self.height - 2 * m)))

    def draw(self, surf, origin, problem, view, blink=True, font=None, labels="off", tree=True, step=None):
        pygame.draw.rect(surf, C["panel"], (origin[0], origin[1], self.width, self.height))
        big = self.width >= 450
        for a, nb in problem.roads.items():
            for b, c in nb:
                if a < b:
                    pa, pb = self.at(problem, origin, a), self.at(problem, origin, b)
                    pygame.draw.line(surf, (110, 115, 135), pa, pb, 2)
                    if big:
                        t = self._font(18).render(str(c), True, (140, 145, 165))
                        surf.blit(t, t.get_rect(center=((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2 - 8)))
        if tree:
            for a, b in view.edges:
                pygame.draw.line(surf, C["explored"], self.at(problem, origin, a), self.at(problem, origin, b), 4)
            for a, b in view.edges2:
                pygame.draw.line(surf, C["explored2"], self.at(problem, origin, a), self.at(problem, origin, b), 4)
        if view.path:
            pts = [self.at(problem, origin, s) for s in view.path]
            pygame.draw.lines(surf, C["path"], False, pts, 6 if big else 3)
        r = self.r
        for i in range(len(problem.pos)):
            p = self.at(problem, origin, i)
            pygame.draw.circle(surf, state_color(i, view, blink, C["open"]), p, r)
            ring = C["start"] if i == problem.start() else C["goal"] if i == problem.goal else (60, 64, 80)
            pygame.draw.circle(surf, ring, p, r, 4 if ring != (60, 64, 80) else 2)
            if r >= 9:
                t = self._font(r * 1.25).render(problem.names[i], True, C["ink"])
                surf.blit(t, t.get_rect(center=p))
            if labels != "off" and big:
                v = (problem.heuristic(i) if labels == "h" else
                     view.g.get(i) if labels == "g" else
                     (view.g[i] + problem.heuristic(i)) if i in view.g else None)
                if v is not None:
                    t = self._font(20).render(num(v), True, C["hi"])
                    surf.blit(t, t.get_rect(midtop=(p[0], p[1] + r + 2)))
