"""Draws a GridMaze + a View. Knows pygame; algorithms do not."""
import pygame

COLORS = dict(
    bg=(24, 26, 33), wall=(38, 42, 58), open=(236, 238, 243), mud=(201, 170, 125),
    explored=(112, 200, 125), explored_mud=(80, 160, 95), frontier=(252, 214, 70),
    picked=(255, 128, 0), added=(70, 200, 235), skipped=(240, 150, 150),
    tree=(36, 100, 56), path=(225, 30, 100), start=(60, 110, 240), goal=(230, 60, 60),
)


class GridRenderer:
    def __init__(self, problem, max_px):
        self.cell = max(4, max_px // max(problem.rows, problem.cols))
        self.width, self.height = problem.cols * self.cell, problem.rows * self.cell

    def center(self, s, origin):
        return (origin[0] + s[1] * self.cell + self.cell // 2,
                origin[1] + s[0] * self.cell + self.cell // 2)

    def draw(self, surf, origin, problem, view, blink=True, font=None):
        ox, oy, cs = origin[0], origin[1], self.cell
        C = COLORS
        for r in range(problem.rows):
            for c in range(problem.cols):
                s = (r, c)
                if problem.grid[r][c] == 1:
                    color = C["wall"]
                else:
                    mud = problem.weights is not None and problem.weights[r][c] > 1
                    color = C["mud"] if mud else C["open"]
                    if s == view.picked:
                        color = C["picked"]
                    elif blink and s in view.added:
                        color = C["added"]
                    elif blink and s in view.skipped:
                        color = C["skipped"]
                    elif s in view.frontier:
                        color = C["frontier"]
                    elif s in view.explored:
                        color = C["explored_mud"] if mud else C["explored"]
                pygame.draw.rect(surf, color, (ox + c * cs, oy + r * cs, cs - 1, cs - 1))

        for a, b in view.edges:  # the search tree: who discovered whom
            pygame.draw.line(surf, C["tree"], self.center(a, origin), self.center(b, origin), 2)

        if view.path:  # final answer on top
            pts = [self.center(s, origin) for s in view.path]
            pygame.draw.lines(surf, C["path"], False, pts, max(3, cs // 4))
            for p in pts:
                pygame.draw.circle(surf, C["path"], p, max(2, cs // 8))

        for s, col, ch in ((problem.start(), C["start"], "S"), (problem.goal, C["goal"], "G")):
            x, y = ox + s[1] * cs, oy + s[0] * cs
            pygame.draw.rect(surf, col, (x, y, cs - 1, cs - 1))
            if font:
                t = font.render(ch, True, (255, 255, 255))
                surf.blit(t, t.get_rect(center=(x + cs // 2, y + cs // 2)))
