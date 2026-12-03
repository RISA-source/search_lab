"""One picture per frontier TYPE (not per algorithm):
   queue    -> a pipe: cells leave at the OUT end, new cells join at the IN end
   stack    -> a pile: the TOP is picked next, new cells land on top
   priority -> a sorted table with g, h and the key it is sorted by"""
import pygame

from core.util import num
from ui.theme import C


def _t(surf, font, s, x, y, color=None):
    surf.blit(font.render(s, True, color or C["text"]), (x, y))
    return y + font.get_height() + 3


def _entries(step_list, detailed):
    return [(s, k, f) for s, k, f in step_list if detailed or f == ""]


def queue_pipe(surf, font, x, y, w, entries, total, problem, added, title, detailed):
    y = _t(surf, font, title, x, y, C["dim"])
    _t(surf, font, "<- OUT (picked next)", x, y, C["dim"])
    tag = font.render("IN (new cells join) <-", True, C["dim"])
    surf.blit(tag, (x + w - tag.get_width(), y))
    y += font.get_height() + 4
    pygame.draw.rect(surf, C["panel"], (x, y, w, 34), border_radius=8)
    pygame.draw.rect(surf, C["dim"], (x, y, w, 34), 1, border_radius=8)
    if not entries:
        _t(surf, font, "(empty)", x + 10, y + 9, C["dim"])
        return y + 40
    bx, shown = x + 5, 0
    for i, (s, k, f) in enumerate(entries):
        label = problem.short(s)
        bw = font.size(label)[0] + 12
        if bx + bw > x + w - 52:
            break
        r = pygame.Rect(bx, y + 5, bw, 24)
        pygame.draw.rect(surf, C["added"] if s in added and f == "" else C["btn_on"] if f == "" else C["btn"], r, border_radius=5)
        if i == 0:
            pygame.draw.rect(surf, C["picked"], r, 2, border_radius=5)
        _t(surf, font, label, bx + 6, y + 9, C["ink"] if s in added and f == "" else (C["text"] if f == "" else C["dim"]))
        bx += bw + 4
        shown += 1
    rest = total - sum(1 for e in entries[:shown] if e[2] == "")
    if rest > 0:
        _t(surf, font, f"+{rest}", x + w - 46, y + 9, C["dim"])
    return y + 40


def stack_pile(surf, font, x, y, w, ymax, entries, total, problem, added, detailed):
    y = _t(surf, font, "TOP of the stack = picked next. New cells land on top.", x, y, C["dim"])
    rows = max(1, int((ymax - y) // 24) - 1)
    bw = min(w - 20, 190)
    for i, (s, k, f) in enumerate(entries[:rows]):
        r = pygame.Rect(x, y, bw, 21)
        live = f == ""
        pygame.draw.rect(surf, C["added"] if (s in added and live) else C["btn_on"] if live else C["btn"], r, border_radius=4)
        if i == 0:
            pygame.draw.rect(surf, C["picked"], r, 2, border_radius=4)
        txt = problem.short(s) + ("" if live else f"   ({f})")
        _t(surf, font, txt, x + 8, y + 3, C["ink"] if (s in added and live) else (C["text"] if live else C["dim"]))
        if i == 0:
            _t(surf, font, "<- picked next", x + bw + 8, y + 3, C["picked"])
        y += 24
    if total > sum(1 for e in entries[:rows] if e[2] == ""):
        y = _t(surf, font, f"... +{total - sum(1 for e in entries[:rows] if e[2] == '')} deeper in the pile (bottom)", x, y, C["dim"])
    elif entries:
        y = _t(surf, font, "(bottom of the stack)", x, y, C["dim"])
    return y


def priority_table(surf, font, x, y, w, ymax, entries, total, problem, added, view, result, detailed):
    key = result.key_label or "key"
    y = _t(surf, font, f"Sorted list: LOWEST {key} is picked next", x, y, C["dim"])
    cols = [("cell", 0), ("g", 105), ("h", 150), ("sort key " + key, 195)]
    if not detailed:
        cols = [("cell", 0), ("sort key " + key, 105)]
    for name, cx in cols:
        _t(surf, font, name, x + cx, y, C["dim"])
    y += font.get_height() + 4
    rows = max(1, int((ymax - y) // 22) - 1)
    for i, (s, k, f) in enumerate(entries[:rows]):
        live = f == ""
        if s in added and live:
            pygame.draw.rect(surf, (30, 90, 105), (x - 3, y - 1, w, 21))
        if i == 0:
            pygame.draw.rect(surf, C["picked"], (x - 3, y - 1, w, 21), 1)
        col = C["text"] if live else C["dim"]
        g = view.g.get(s)
        cells = [(problem.short(s) + ("" if live else f" ({f})"), 0, col)]
        if detailed:
            cells += [("-" if g is None else num(g), 105, col), (num(problem.heuristic(s)), 150, col),
                      (num(k) if k is not None else "-", 195, C["hi"] if live else C["dim"])]
        else:
            cells += [(num(k) if k is not None else "-", 105, C["hi"])]
        for txt, cx, c in cells:
            _t(surf, font, txt, x + cx, y, c)
        y += 22
    shown_live = sum(1 for e in entries[:rows] if e[2] == "")
    if total > shown_live:
        y = _t(surf, font, f"... +{total - shown_live} more", x, y, C["dim"])
    return y


def draw_frontier(surf, font, x, y, w, ymax, problem, result, step, view, detailed):
    added = view.added
    if step.frontier2 or step.frontier_total and result.algorithm == "Bidir":
        y = queue_pipe(surf, font, x, y, w, _entries(step.frontier, detailed), step.frontier_total, problem, added,
                       "Queue A (search from the start)", detailed)
        return queue_pipe(surf, font, x, y, w, _entries(step.frontier2, detailed), step.frontier2_total, problem, added,
                          "Queue B (search from the goal)", detailed)
    entries = _entries(step.frontier, detailed)
    if result.kind == "queue":
        return queue_pipe(surf, font, x, y, w, entries, step.frontier_total, problem, added,
                          "Frontier = QUEUE (first in, first out)", detailed)
    if result.kind == "stack":
        return stack_pile(surf, font, x, y, w, ymax, entries, step.frontier_total, problem, added, detailed)
    return priority_table(surf, font, x, y, w, ymax, entries, step.frontier_total, problem, added, view, result, detailed)
