import pygame

from core.util import num
from ui.theme import C, state_color


class GridRenderer:
    editable = True

    def __init__(self, problem, max_px):
        self.cell = max(4, max_px // max(problem.rows, problem.cols))
        self.width, self.height = problem.cols * self.cell, problem.rows * self.cell
        self._fonts = {}

    def _font(self, size):
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def center(self, s, origin):
        return (origin[0] + s[1] * self.cell + self.cell // 2, origin[1] + s[0] * self.cell + self.cell // 2)

    def state_at(self, pos, origin, problem):
        x, y = pos[0] - origin[0], pos[1] - origin[1]
        if 0 <= x < self.width and 0 <= y < self.height:
            return (y // self.cell, x // self.cell)
        return None

    def draw(self, surf, origin, problem, view, blink=True, font=None, labels="off", tree=True, step=None):
        ox, oy, cs = origin[0], origin[1], self.cell
        gap = 1 if cs >= 8 else 0
        for r in range(problem.rows):
            for c in range(problem.cols):
                s = (r, c)
                if problem.grid[r][c] == 1:
                    color = C["wall"]
                else:
                    mud = problem.weights is not None and problem.weights[r][c] > 1
                    color = state_color(s, view, blink, C["mud"] if mud else C["open"],
                                        C["explored_mud"] if mud else None)
                pygame.draw.rect(surf, color, (ox + c * cs, oy + r * cs, cs - gap, cs - gap))

        if tree:
            w = 2 if cs >= 16 else 1
            for a, b in view.edges:
                pygame.draw.line(surf, C["tree"], self.center(a, origin), self.center(b, origin), w)
            for a, b in view.edges2:
                pygame.draw.line(surf, C["tree2"], self.center(a, origin), self.center(b, origin), w)

        if labels != "off" and cs >= 16:
            lf = self._font(int(cs * 0.62))
            if labels == "h":
                items = [((r, c), problem.heuristic((r, c))) for r in range(problem.rows)
                         for c in range(problem.cols) if problem.grid[r][c] == 0]
            else:
                items = [(s, v if labels == "g" else v + problem.heuristic(s))
                         for s, v in view.g.items() if problem.grid[s[0]][s[1]] == 0]
            for s, v in items:
                t = lf.render(num(v), True, C["ink"])
                surf.blit(t, t.get_rect(center=self.center(s, origin)))

        if view.path:
            pts = [self.center(s, origin) for s in view.path]
            pygame.draw.lines(surf, C["path"], False, pts, max(2, cs // 4))
            for p in pts:
                pygame.draw.circle(surf, C["path"], p, max(2, cs // 8))

        for s, col, ch in ((problem.start(), C["start"], "S"), (problem.goal, C["goal"], "G")):
            x, y = ox + s[1] * cs, oy + s[0] * cs
            pygame.draw.rect(surf, col, (x, y, cs - gap, cs - gap))
            if cs >= 14:
                t = self._font(int(cs * 0.8)).render(ch, True, (255, 255, 255))
                surf.blit(t, t.get_rect(center=(x + cs // 2, y + cs // 2)))
