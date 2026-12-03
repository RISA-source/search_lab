C = dict(
    bg=(24, 26, 33), panel=(34, 37, 48), wall=(38, 42, 58), open=(236, 238, 243), mud=(201, 170, 125),
    explored=(112, 200, 125), explored_mud=(80, 160, 95), frontier=(252, 214, 70),
    picked=(255, 128, 0), added=(70, 200, 235), skipped=(240, 150, 150),
    tree=(36, 100, 56), path=(225, 30, 100), start=(60, 110, 240), goal=(230, 60, 60),
    explored2=(170, 130, 225), frontier2=(215, 175, 255), tree2=(110, 70, 170),
    text=(232, 233, 238), dim=(150, 155, 170), good=(120, 220, 130), bad=(255, 110, 110),
    hi=(252, 214, 70), ink=(20, 20, 30), btn=(52, 57, 74), btn_on=(86, 98, 140),
)


def state_color(s, v, blink, base, explored_alt=None):
    """Priority of colors for one state: picked > just added > skipped > frontier > explored."""
    if s == v.picked or s == v.picked2:
        return C["picked"]
    if blink and s in v.added:
        return C["added"]
    if blink and s in v.skipped:
        return C["skipped"]
    if s in v.frontier:
        return C["frontier"]
    if s in v.frontier2:
        return C["frontier2"]
    if s in v.explored:
        return explored_alt or C["explored"]
    if s in v.explored2:
        return C["explored2"]
    return base
