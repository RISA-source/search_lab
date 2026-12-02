"""The step player: scrub through a recorded search like a video."""
import pygame

from algorithms import ALGORITHMS
from core.view import build_view
from envs.grid_maze import GENERATORS
from envs.grid_maze.renderer import GridRenderer, COLORS

PANEL_W, MARGIN, WIN_H = 390, 10, 720
SPEEDS = [0.8, 0.4, 0.2, 0.1, 0.05, 0.02]  # seconds per auto-play step
TEXT, DIM, GOOD, BAD = (232, 233, 238), (150, 155, 170), (120, 220, 130), (255, 110, 110)


class Player:
    def __init__(self, generator="backtracker", size=12, seed=7, algo="BFS",
                 braid=0.10, mud=0.0, maze_px=650):
        pygame.font.init()
        self.font = pygame.font.Font(None, 23)
        self.small = pygame.font.Font(None, 19)
        self.big = pygame.font.Font(None, 34)
        self.generator, self.size, self.seed = generator, size, seed
        self.braid, self.mud, self.maze_px = braid, mud, maze_px
        self.names = list(ALGORITHMS)
        self.algo = algo if algo in ALGORITHMS else self.names[0]
        self.playing, self.speed, self._acc = False, 2, 0.0
        self.rebuild()

    # ---- state -------------------------------------------------------
    def rebuild(self):
        self.problem = GENERATORS[self.generator](self.size, self.size, self.seed, self.braid, self.mud)
        self.results = {n: fn(self.problem) for n, fn in ALGORITHMS.items()}
        costs = [r.cost for r in self.results.values() if r.path]
        self.optimal = min(costs) if costs else None
        self.renderer = GridRenderer(self.problem, self.maze_px)
        self.index, self.playing = 0, False

    @property
    def result(self):
        return self.results[self.algo]

    @property
    def last_index(self):
        return len(self.result.steps) - 1

    def window_size(self):
        return (self.renderer.width + 2 * MARGIN + PANEL_W, max(self.renderer.height + 2 * MARGIN, WIN_H))

    # ---- input -------------------------------------------------------
    def handle_key(self, key):
        k = pygame
        if key == k.K_ESCAPE:
            return False
        if key == k.K_RIGHT:
            self.index, self.playing = min(self.index + 1, self.last_index), False
        elif key == k.K_LEFT:
            self.index, self.playing = max(self.index - 1, 0), False
        elif key == k.K_HOME:
            self.index, self.playing = 0, False
        elif key == k.K_END:
            self.index, self.playing = self.last_index, False
        elif key == k.K_SPACE:
            if self.index >= self.last_index:
                self.index = 0
            self.playing = not self.playing
        elif key == k.K_UP:
            self.speed = min(self.speed + 1, len(SPEEDS) - 1)
        elif key == k.K_DOWN:
            self.speed = max(self.speed - 1, 0)
        elif k.K_1 <= key <= k.K_9 and key - k.K_1 < len(self.names):
            self.algo, self.index = self.names[key - k.K_1], 0
        elif key == k.K_n:
            self.seed += 1; self.rebuild()
        elif key == k.K_p:
            self.seed = max(0, self.seed - 1); self.rebuild()
        elif key == k.K_b:
            self.braid = {0.0: 0.1, 0.1: 0.25}.get(self.braid, 0.0); self.rebuild()
        elif key == k.K_m:
            self.mud = 0.0 if self.mud else 0.2; self.rebuild()
        elif key == k.K_g:
            gens = list(GENERATORS)
            self.generator = gens[(gens.index(self.generator) + 1) % len(gens)]; self.rebuild()
        return True

    def update(self, dt):
        if not self.playing:
            return
        self._acc += dt
        while self._acc >= SPEEDS[self.speed] and self.index < self.last_index:
            self._acc -= SPEEDS[self.speed]
            self.index += 1
        if self.index >= self.last_index:
            self.playing = False

    # ---- drawing -----------------------------------------------------
    def _text(self, surf, s, x, y, font=None, color=TEXT):
        font = font or self.font
        surf.blit(font.render(s, True, color), (x, y))
        return y + font.get_height() + 3

    def _wrap(self, s, font, width):
        lines, cur = [], ""
        for w in s.split():
            t = (cur + " " + w).strip()
            if font.size(t)[0] <= width:
                cur = t
            else:
                lines.append(cur); cur = w
        return lines + [cur] if cur else lines

    def draw(self, surf, blink=True):
        surf.fill(COLORS["bg"])
        view = build_view(self.result, self.index)
        self.renderer.draw(surf, (MARGIN, MARGIN), self.problem, view, blink, self.font)
        x = self.renderer.width + 2 * MARGIN + 10
        W = self.window_size()[1]
        tw = PANEL_W - 24
        r, st = self.result, self.result.steps[self.index]

        y = self._text(surf, f"{self.algo}", x, MARGIN, self.big)
        # algorithm selector row
        ax = x
        for i, n in enumerate(self.names):
            lab = f"{i + 1}:{n}"
            col = (252, 214, 70) if n == self.algo else DIM
            surf.blit(self.small.render(lab, True, col), (ax, y))
            ax += self.small.size(lab)[0] + 12
        y += 24
        opts = f"{self.generator}  seed {self.seed}  loops {int(self.braid * 100)}%  mud {int(self.mud * 100)}%"
        y = self._text(surf, opts, x, y, self.small, DIM) + 4
        y = self._text(surf, f"Step {self.index} / {self.last_index}", x, y, self.font)
        y = self._text(surf, f"Explored {len(build_view(r, self.index).explored)}   "
                             f"Frontier {len(st.frontier)}   Max frontier {r.max_frontier}", x, y, self.small, DIM) + 4

        for line in self._wrap(st.caption, self.small, tw):
            y = self._text(surf, line, x, y, self.small)
        y += 6

        if self.index == self.last_index:
            if r.path:
                gap = r.cost - self.optimal
                y = self._text(surf, f"Path: {len(r.path) - 1} moves, cost {r.cost}", x, y, self.font, GOOD)
                msg = "OPTIMAL" if gap == 0 else f"NOT optimal: +{gap} over best ({self.optimal})"
                y = self._text(surf, msg, x, y, self.font, GOOD if gap == 0 else BAD)
            else:
                y = self._text(surf, "No path exists", x, y, self.font, BAD)
            y += 4

        legend_y = W - 150
        head = "Frontier (next pick first)"
        if r.key_label:
            head += f"   [{r.key_label} = priority]"
        y = self._text(surf, head, x, y, self.small, DIM)
        rows = max(0, min(len(st.frontier), (legend_y - y - 20) // 19))
        added = {s for s, o, _ in st.examined if o == "added"}
        for i, (s, key) in enumerate(st.frontier[:rows]):
            if s in added:
                pygame.draw.rect(surf, (30, 90, 105), (x - 4, y - 1, tw, 18))
            lab = ("NEXT> " if i == 0 else "      ") + self.problem.describe(s)
            if key is not None:
                lab += f"   {r.key_label}={key}"
            y = self._text(surf, lab, x, y - 1, self.small) + -1
        if len(st.frontier) > rows:
            self._text(surf, f"... +{len(st.frontier) - rows} more", x, y, self.small, DIM)

        # legend
        items = [("picked", "picked now"), ("added", "just added"), ("skipped", "skipped"),
                 ("frontier", "frontier"), ("explored", "explored"), ("path", "final path"),
                 ("mud", "mud (cost 5)"), ("tree", "search tree")]
        for i, (ck, label) in enumerate(items):
            cx, cy = x + (i % 2) * 175, legend_y + (i // 2) * 21
            pygame.draw.rect(surf, COLORS[ck], (cx, cy + 2, 14, 14))
            self._text(surf, label, cx + 20, cy, self.small, DIM)
        help_ = "Left/Right step  Space play  Up/Down speed  Home/End  1-5 algo  N/P seed  B loops  M mud  G generator"
        for i, line in enumerate(self._wrap(help_, self.small, tw)):
            self._text(surf, line, x, W - 52 + i * 17, self.small, (110, 115, 130))

    def run(self):
        pygame.init()
        screen = pygame.display.set_mode(self.window_size())
        pygame.display.set_caption("Search Lab")
        clock, running = pygame.time.Clock(), True
        while running:
            dt = clock.tick(60) / 1000
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.KEYDOWN:
                    running = self.handle_key(e.key)
                    if screen.get_size() != self.window_size():
                        screen = pygame.display.set_mode(self.window_size())
            self.update(dt)
            self.draw(screen, blink=(pygame.time.get_ticks() // 350) % 2 == 0)
            pygame.display.flip()
        pygame.quit()
