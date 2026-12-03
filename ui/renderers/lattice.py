import pygame

from core.util import num
from ui.theme import C, state_color


class LatticeRenderer:
    """Water jugs: every possible (A litres, B litres) pair is one square."""
    editable = False

    def __init__(self, problem, max_px):
        n = max(problem.a, problem.b) + 1
        self.cell = min(72, max_px // n)
        self.width, self.height = (problem.a + 1) * self.cell, (problem.b + 1) * self.cell + 26
        self._fonts = {}

    def _font(self, size):
        size = max(8, int(size))
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def center(self, s, origin):
        return (origin[0] + s[0] * self.cell + self.cell // 2, origin[1] + s[1] * self.cell + self.cell // 2)

    def draw(self, surf, origin, problem, view, blink=True, font=None, labels="off", tree=True, step=None):
        ox, oy, cs = origin[0], origin[1], self.cell
        f = self._font(cs * 0.34)
        for x in range(problem.a + 1):
            for y in range(problem.b + 1):
                s = (x, y)
                base = (255, 215, 215) if problem.is_goal(s) else C["open"]
                pygame.draw.rect(surf, state_color(s, view, blink, base), (ox + x * cs, oy + y * cs, cs - 2, cs - 2))
                if cs >= 30:
                    t = f.render(f"{x}|{y}", True, C["ink"])
                    surf.blit(t, t.get_rect(center=self.center(s, origin)))
                if labels != "off" and cs >= 40 and s in view.g:
                    t = self._font(16).render(num(view.g[s]), True, C["ink"])
                    surf.blit(t, (ox + x * cs + 3, oy + y * cs + 2))
        if tree:
            for a, b in view.edges:
                pygame.draw.line(surf, C["tree"], self.center(a, origin), self.center(b, origin), 2)
        if view.path:
            pts = [self.center(s, origin) for s in view.path]
            pygame.draw.lines(surf, C["path"], False, pts, 4)
        pygame.draw.rect(surf, C["start"], (ox, oy, cs - 2, cs - 2), 4)
        axis = self._font(20).render("A litres across, B litres down. Red tint = goal states.", True, C["dim"])
        surf.blit(axis, (ox, oy + (problem.b + 1) * cs + 4))
