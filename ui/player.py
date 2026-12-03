"""The step player: scrub through recorded searches like a video, explore, edit, race."""
import json
import os

import pygame

from algorithms import ALGORITHMS
from analysis.metrics import optimal_cost
from core.util import num
from core.view import View, build_view
from envs.grid_maze.environment import GridMaze
from envs.registry import ENVIRONMENTS, resolve_options
from ui.frontier_views import draw_frontier
from ui.renderers import RENDERERS
from ui.theme import C

WIN, MARGIN, COL_W, TILE_PX = (1280, 720), 10, 300, 225
SPEEDS = [(0.8, 1), (0.4, 1), (0.2, 1), (0.1, 1), (0.05, 1), (0.02, 1), (0.016, 4), (0.016, 15)]
LABEL_MODES = ("off", "g", "h", "f")
SAVE_FILE = "maze_save.json"
SKIP_WHY = {
    "already explored": "A skipped cell was already finished, so there is no point doing it twice.",
    "already in frontier": "A skipped cell is already waiting in the list; BFS never queues a cell twice.",
    "cheaper way known": "A skipped cell is already reachable at a lower cost, so this longer route is dropped.",
    "depth limit": "Cells beyond the depth limit are cut off and never added.",
    "over the f limit": "Cells whose f = g + h is above this round's limit are cut off.",
    "already reached as shallow": "That cell was already reached at the same or a shallower depth.",
    "already discovered": "That cell was already discovered by this side.",
}
LEGEND = [("picked", "picked now"), ("added", "just added"), ("skipped", "skipped"), ("frontier", "frontier"),
          ("explored", "explored"), ("path", "final path"), ("mud", "mud (cost 5)"), ("tree", "search tree"),
          ("explored2", "B side explored"), ("frontier2", "B side frontier")]
HELP = ("Keys: Left/Right step, Space play, Up/Down speed, Home/End, 1-0 or Tab algorithm, E environment, "
        "N/P seed, R race, V detail, L labels, T tree, X explain, [ ] depth limit, option letters in [brackets]. "
        "Grid mouse: drag to paint walls, drag S or G, Shift+click moves S, Ctrl+click moves G, Ctrl+S / Ctrl+L save / load.")


class Player:
    def __init__(self, env="grid", seed=7, algo="BFS", opts=None, maze_px=620,
                 labels="off", detailed=True, race=False):
        pygame.font.init()
        self.font, self.small = pygame.font.Font(None, 21), pygame.font.Font(None, 18)
        self.big, self.mid = pygame.font.Font(None, 34), pygame.font.Font(None, 24)
        self.env, self.seed, self.maze_px = env, seed, maze_px
        spec = ENVIRONMENTS[env]
        vals = resolve_options(spec, opts)
        self.opt_idx = {o.name: o.values.index(vals[o.name]) for o in spec.options}
        self.names = list(ALGORITHMS)
        self.algo = next((n for n in self.names if n.lower() == algo.lower()), self.names[0])
        self.index, self.playing, self.speed, self._acc = 0, False, 2, 0.0
        self.labels, self.tree, self.explain, self.detailed, self.race = labels, True, False, detailed, race
        self.limit, self.custom, self.editing, self.drag, self.paint = 60, False, False, None, True
        self._clicks, self._vcache = [], {}
        self.rebuild()

    # ---- state -------------------------------------------------------
    @property
    def spec(self):
        return ENVIRONMENTS[self.env]

    @property
    def result(self):
        return self.results[self.algo]

    @property
    def last_index(self):
        return len(self.result.steps) - 1

    def _last(self):
        return max(len(r.steps) - 1 for r in self.results.values()) if self.race else self.last_index

    def window_size(self):
        return WIN

    def rebuild(self):
        vals = {o.name: o.values[self.opt_idx[o.name]] for o in self.spec.options}
        self.problem, self.custom = self.spec.make(self.seed, **vals), False
        self.recompute()

    def recompute(self):
        self.results = {n: fn(self.problem, limit=self.limit) for n, fn in ALGORITHMS.items()}
        self.optimal = optimal_cost(self.problem)
        self.renderer = RENDERERS[self.env](self.problem, self.maze_px)
        self.tile_renderer = RENDERERS[self.env](self.problem, TILE_PX)
        self.index, self.playing, self._vcache = 0, False, {}

    def view_of(self, name, idx):
        c = self._vcache.get(name)
        if c and c[0] == idx:
            return c[1]
        v = build_view(self.results[name], idx)
        self._vcache[name] = (idx, v)
        return v

    # ---- actions (keys and buttons share these) ---------------------
    def go(self, i):
        self.index = max(0, min(i, self._last()))

    def act_step(self, d):
        self.playing = False
        self.go(self.index + d)

    def act_play(self):
        if self.index >= self._last():
            self.index = 0
        self.playing = not self.playing

    def act_speed(self, d):
        self.speed = max(0, min(self.speed + d, len(SPEEDS) - 1))

    def act_algo(self, name):
        self.algo, self.index, self.playing = name, 0, False

    def act_next_algo(self):
        self.act_algo(self.names[(self.names.index(self.algo) + 1) % len(self.names)])

    def act_env(self):
        envs = list(ENVIRONMENTS)
        self.env = envs[(envs.index(self.env) + 1) % len(envs)]
        self.opt_idx = {o.name: o.default for o in self.spec.options}
        self.rebuild()

    def act_seed(self, d):
        self.seed = max(0, self.seed + d)
        self.rebuild()

    def act_option(self, name):
        opt = next(o for o in self.spec.options if o.name == name)
        self.opt_idx[name] = (self.opt_idx[name] + 1) % len(opt.values)
        if self.env == "grid" and self.custom and name in ("heuristic", "moves"):
            setattr(self.problem, "heur" if name == "heuristic" else "moves", opt.values[self.opt_idx[name]])
            self.recompute()          # keep the hand-drawn maze, just change the rule
        else:
            self.rebuild()

    def act_labels(self):
        self.labels = LABEL_MODES[(LABEL_MODES.index(self.labels) + 1) % len(LABEL_MODES)]

    def act_toggle(self, attr):
        setattr(self, attr, not getattr(self, attr))
        self.index = min(self.index, self._last())

    def act_limit(self, d):
        self.limit = max(5, self.limit + d)
        self.results["DLS"] = ALGORITHMS["DLS"](self.problem, limit=self.limit)
        self._vcache.pop("DLS", None)
        if self.algo == "DLS":
            self.index = 0

    def save(self):
        if self.env == "grid":
            with open(SAVE_FILE, "w") as f:
                json.dump(self.problem.to_dict(), f)

    def load(self, path=SAVE_FILE):
        if os.path.exists(path):
            with open(path) as f:
                self.problem = GridMaze.from_dict(json.load(f))
            self.env, self.custom = "grid", True
            self.recompute()

    # ---- input -------------------------------------------------------
    def handle_key(self, key, mods=0):
        k, ctrl = pygame, mods & pygame.KMOD_CTRL
        if key == k.K_ESCAPE:
            return False
        if ctrl and key == k.K_s:
            self.save()
        elif ctrl and key == k.K_l:
            self.load()
        elif key == k.K_RIGHT:
            self.act_step(1)
        elif key == k.K_LEFT:
            self.act_step(-1)
        elif key == k.K_HOME:
            self.playing, self.index = False, 0
        elif key == k.K_END:
            self.playing, self.index = False, self._last()
        elif key == k.K_SPACE:
            self.act_play()
        elif key == k.K_UP:
            self.act_speed(1)
        elif key == k.K_DOWN:
            self.act_speed(-1)
        elif key == k.K_TAB:
            self.act_next_algo()
        elif k.K_0 <= key <= k.K_9:
            i = 9 if key == k.K_0 else key - k.K_1
            if i < len(self.names):
                self.act_algo(self.names[i])
        elif key == k.K_e:
            self.act_env()
        elif key == k.K_n:
            self.act_seed(1)
        elif key == k.K_p:
            self.act_seed(-1)
        elif key == k.K_r:
            self.act_toggle("race")
        elif key == k.K_v:
            self.act_toggle("detailed")
        elif key == k.K_l:
            self.act_labels()
        elif key == k.K_t:
            self.act_toggle("tree")
        elif key == k.K_x:
            self.act_toggle("explain")
        elif key == k.K_LEFTBRACKET:
            self.act_limit(-10)
        elif key == k.K_RIGHTBRACKET:
            self.act_limit(10)
        else:
            for o in self.spec.options:
                if key == ord(o.key):
                    self.act_option(o.name)
        return True

    def mouse_down(self, pos, mods=0):
        for rect, action in reversed(self._clicks):
            if rect.collidepoint(pos):
                action()
                return
        if self.race or not getattr(self.renderer, "editable", False):
            return
        s = self.renderer.state_at(pos, (MARGIN, MARGIN), self.problem)
        if s is None:
            return
        p = self.problem
        self.editing = self.custom = True
        if mods & pygame.KMOD_SHIFT:
            p.move_start(s)
        elif mods & pygame.KMOD_CTRL:
            p.move_goal(s)
        elif s == p.start():
            self.drag = "start"
        elif s == p.goal:
            self.drag = "goal"
        else:
            self.paint, self.drag = p.grid[s[0]][s[1]] == 0, "paint"
            p.set_wall(s, self.paint)

    def mouse_move(self, pos):
        if not self.drag:
            return
        s = self.renderer.state_at(pos, (MARGIN, MARGIN), self.problem)
        if s is None:
            return
        if self.drag == "start":
            self.problem.move_start(s)
        elif self.drag == "goal":
            self.problem.move_goal(s)
        else:
            self.problem.set_wall(s, self.paint)

    def mouse_up(self):
        if self.editing:
            self.editing, self.drag = False, None
            self.recompute()

    def update(self, dt):
        if not self.playing:
            return
        self._acc += dt
        interval, per = SPEEDS[self.speed]
        while self._acc >= interval:
            self._acc -= interval
            self.index = min(self.index + per, self._last())
        if self.index >= self._last():
            self.playing = False

    # ---- drawing helpers ---------------------------------------------
    def _text(self, surf, s, x, y, font=None, color=None):
        font = font or self.font
        surf.blit(font.render(s, True, color or C["text"]), (x, y))
        return y + font.get_height() + 3

    def _wrap(self, s, font, width):
        lines, cur = [], ""
        for w in s.split():
            t = (cur + " " + w).strip()
            if font.size(t)[0] <= width:
                cur = t
            else:
                lines.append(cur)
                cur = w
        return lines + [cur] if cur else lines

    def _paragraph(self, surf, s, x, y, w, font, color, max_lines):
        lines = self._wrap(s, font, w)
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1][:max(0, len(lines[-1]) - 3)] + "..."
        for line in lines:
            y = self._text(surf, line, x, y, font, color)
        return y

    def _flow(self, surf, items, x, y, maxw):
        bx = x
        for label, action, active in items:
            tw = self.small.size(label)[0] + 14
            if bx + tw > x + maxw:
                bx, y = x, y + 28
            r = pygame.Rect(bx, y, tw, 24)
            pygame.draw.rect(surf, C["btn_on"] if active else C["btn"], r, border_radius=5)
            t = self.small.render(label, True, C["text"])
            surf.blit(t, t.get_rect(center=r.center))
            self._clicks.append((r, action))
            bx += tw + 5
        return y + 31

    def _controls(self):
        return [("|<", lambda: self.go(0), False), ("<", lambda: self.act_step(-1), False),
                ("Pause" if self.playing else "Play", self.act_play, self.playing),
                (">", lambda: self.act_step(1), False), (">|", lambda: self.go(self._last()), False),
                ("Slower", lambda: self.act_speed(-1), False), ("Faster", lambda: self.act_speed(1), False)]

    def _explain_text(self, r, st):
        if st.index == 0:
            return "The frontier starts with only the start. Each step: pick one cell, look at its neighbors, add the new ones."
        if st.is_goal:
            return "The goal was picked. Follow the parent links backwards to rebuild the path."
        if st.picked is None:
            return ""
        parts = [r.why.get("pick", "")]
        if any(o == "added" for _, o, _, _ in st.examined):
            parts.append(r.why.get("push", ""))
        reasons = []
        for _, o, detail, _ in st.examined:
            if o == "skipped" and detail in SKIP_WHY and SKIP_WHY[detail] not in reasons:
                reasons.append(SKIP_WHY[detail])
        return " ".join(parts + reasons[:2])

    # ---- drawing -----------------------------------------------------
    def draw(self, surf, blink=True):
        self._clicks = []
        surf.fill(C["bg"])
        if self.race:
            self._draw_race(surf, blink)
        else:
            self._draw_main(surf, blink)

    def _draw_main(self, surf, blink):
        r = self.result
        st = r.steps[self.index]
        view = View() if self.editing else self.view_of(self.algo, self.index)
        self.renderer.draw(surf, (MARGIN, MARGIN), self.problem, view, blink, self.font, self.labels, self.tree, st)
        xa = self.renderer.width + 2 * MARGIN + 4
        self._draw_info(surf, xa, view, st, r)
        self._draw_tools(surf, xa + COL_W + 12, r, st)

    def _draw_info(self, surf, x, view, st, r):
        w, y = COL_W, MARGIN
        y = self._text(surf, self.algo + (f"  (limit {self.limit})" if self.algo == "DLS" else ""), x, y, self.big)
        ax, ay = x, y
        for i, n in enumerate(self.names):
            lab = f"{(i + 1) % 10}:{n}"
            tw = self.small.size(lab)[0] + 10
            if ax + tw > x + w:
                ax, ay = x, ay + 23
            rect = pygame.Rect(ax, ay, tw, 20)
            pygame.draw.rect(surf, C["btn_on"] if n == self.algo else C["btn"], rect, border_radius=4)
            surf.blit(self.small.render(lab, True, C["hi"] if n == self.algo else C["text"]), (ax + 5, ay + 3))
            self._clicks.append((rect, lambda n=n: self.act_algo(n)))
            ax += tw + 4
        y = ay + 28
        opts = ", ".join(o.label(self.opt_idx[o.name]) for o in self.spec.options)
        head = f"{self.spec.label}, seed {self.seed}" + (" (edited)" if self.custom else "") + f": {opts}"
        y = self._paragraph(surf, head, x, y, w, self.small, C["dim"], 3) + 2
        y = self._text(surf, f"Step {st.index} / {self.last_index}", x, y, self.font)
        explored = len(view.explored) + len(view.explored2)
        y = self._text(surf, f"Explored {explored}   Frontier {st.frontier_total + st.frontier2_total}   Max frontier {r.max_frontier}",
                       x, y, self.small, C["dim"]) + 3
        y = self._paragraph(surf, st.caption, x, y, w, self.small, C["text"], 6) + 3
        if self.explain:
            y = self._paragraph(surf, "Why: " + self._explain_text(r, st), x, y, w, self.small, C["hi"], 7) + 3

        if self.index == self.last_index and not self.editing:
            if r.path:
                y = self._text(surf, f"Path: {len(r.path) - 1} moves, cost {num(r.cost)}", x, y, self.font, C["good"])
                if self.optimal is not None:
                    gap = r.cost - self.optimal
                    ok = abs(gap) < 1e-9
                    y = self._text(surf, "OPTIMAL" if ok else f"NOT optimal: +{num(gap)} over best ({num(self.optimal)})",
                                   x, y, self.font, C["good"] if ok else C["bad"])
            elif r.truncated:
                y = self._text(surf, "Cut off by the recording limit", x, y, self.font, C["bad"])
            else:
                y = self._text(surf, "No path found", x, y, self.font, C["bad"])
            y += 3
        draw_frontier(surf, self.small, x, y + 2, w, WIN[1] - 8, self.problem, r, st,
                      View() if self.editing else self.view_of(self.algo, self.index), self.detailed)

    def _draw_tools(self, surf, x, r, st):
        w, y = COL_W, MARGIN
        y = self._text(surf, "Pseudo-code (lit lines ran this step)", x, y, self.small, C["dim"])
        for key, text in r.pseudo:
            lit = key in st.lines
            if lit:
                pygame.draw.rect(surf, C["hi"], (x - 3, y, w, 16), border_radius=3)
            surf.blit(self.small.render(text, True, C["ink"] if lit else C["dim"]), (x, y + 1))
            y += 17
        y += 8
        y = self._flow(surf, self._controls(), x, y, w)
        y = self._flow(surf, [("Race", lambda: self.act_toggle("race"), self.race),
                              ("Detail", lambda: self.act_toggle("detailed"), self.detailed),
                              (f"Labels: {self.labels}", self.act_labels, self.labels != "off"),
                              ("Tree", lambda: self.act_toggle("tree"), self.tree),
                              ("Explain", lambda: self.act_toggle("explain"), self.explain)], x, y, w)
        items = [(f"Env: {self.spec.label}", self.act_env, False), ("Seed -", lambda: self.act_seed(-1), False),
                 ("Seed +", lambda: self.act_seed(1), False)]
        y = self._flow(surf, items, x, y, w)
        opt_items = [(o.label(self.opt_idx[o.name]) + f" [{o.key.upper()}]", lambda n=o.name: self.act_option(n), False)
                     for o in self.spec.options]
        if self.algo == "DLS":
            opt_items += [("Limit -", lambda: self.act_limit(-10), False), ("Limit +", lambda: self.act_limit(10), False)]
        if self.env == "grid":
            opt_items += [("Save", self.save, False), ("Load", self.load, False)]
        y = self._flow(surf, opt_items, x, y, w)
        y += 2
        for i, (ck, label) in enumerate(LEGEND):
            cx, cy = x + (i % 2) * 150, y + (i // 2) * 19
            pygame.draw.rect(surf, C[ck], (cx, cy + 2, 13, 13))
            self._text(surf, label, cx + 19, cy, self.small, C["dim"])
        y += 5 * 19 + 8
        self._paragraph(surf, HELP, x, y, w, self.small, (110, 115, 130), 9)

    def _draw_race(self, surf, blink):
        last, cols, pitch_x = self._last(), 5, 253
        self._text(surf, f"RACE: same {self.spec.label.lower()}, every algorithm in lockstep.   Step {self.index} / {last}",
                   10, 8, self.mid)
        order = sorted((len(r.steps), n) for n, r in self.results.items() if r.path)
        rank = {n: i + 1 for i, (_, n) in enumerate(order)}
        for i, name in enumerate(self.names):
            ox, oy = 10 + (i % cols) * pitch_x, 36 + (i // cols) * 300
            r = self.results[name]
            idx = min(self.index, len(r.steps) - 1)
            view, st = self.view_of(name, idx), r.steps[idx]
            done = idx == len(r.steps) - 1
            ok = r.path and self.optimal is not None and abs(r.cost - self.optimal) < 1e-9
            pygame.draw.rect(surf, C["good"] if (done and ok) else C["btn"], (ox - 3, oy - 3, TILE_PX + 6, 22 + self.tile_renderer.height + 52), 2, border_radius=4)
            self._text(surf, name, ox + 4, oy, self.font, C["hi"])
            self.tile_renderer.draw(surf, (ox, oy + 22), self.problem, view, blink, self.small, "off", self.tree, st)
            ty = oy + 26 + self.tile_renderer.height
            self._text(surf, f"step {idx}/{len(r.steps) - 1}   explored {len(view.explored) + len(view.explored2)}", ox + 2, ty, self.small, C["dim"])
            if done:
                if r.path:
                    gap = r.cost - self.optimal if self.optimal is not None else 0
                    msg = f"#{rank[name]}  cost {num(r.cost)}  " + ("OPTIMAL" if ok else f"+{num(gap)}")
                    self._text(surf, msg, ox + 2, ty + 18, self.small, C["good"] if ok else C["bad"])
                else:
                    self._text(surf, "CUT OFF" if r.truncated else "NO PATH", ox + 2, ty + 18, self.small, C["bad"])
        y = self._flow(surf, self._controls() + [("Race: on", lambda: self.act_toggle("race"), True),
                                                 (f"Env: {self.spec.label}", self.act_env, False),
                                                 ("Seed -", lambda: self.act_seed(-1), False), ("Seed +", lambda: self.act_seed(1), False),
                                                 (f"Labels: {self.labels}", self.act_labels, self.labels != "off")], 10, 650, 1260)
        self._flow(surf, [(o.label(self.opt_idx[o.name]) + f" [{o.key.upper()}]", lambda n=o.name: self.act_option(n), False)
                          for o in self.spec.options], 10, y, 1260)

    def run(self):
        pygame.init()
        screen = pygame.display.set_mode(WIN)
        pygame.display.set_caption("Search Lab")
        clock, running = pygame.time.Clock(), True
        while running:
            dt = clock.tick(60) / 1000
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.KEYDOWN:
                    running = self.handle_key(e.key, pygame.key.get_mods())
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.mouse_down(e.pos, pygame.key.get_mods())
                elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
                    self.mouse_move(e.pos)
                elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                    self.mouse_up()
            self.update(dt)
            self.draw(screen, blink=(pygame.time.get_ticks() // 350) % 2 == 0)
            pygame.display.flip()
        pygame.quit()
