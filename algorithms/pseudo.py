"""Pseudo-code shown beside the maze. Each line has a key so the player can
highlight exactly the lines that ran during the current step."""


def pseudo(pop, skip, push, outer=None):
    lines = []
    if outer:
        lines.append(("outer", outer))
    lines += [
        ("init", "frontier = [start]"),
        ("loop", "while frontier is not empty:"),
        ("pop", f"    cell = {pop}"),
        ("goal", "    if cell is the goal: return path"),
        ("for", "    for each neighbor of cell:"),
        ("skip", f"        {skip}"),
        ("push", f"        {push}"),
    ]
    return lines
