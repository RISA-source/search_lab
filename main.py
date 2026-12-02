"""Search Lab entry point.

  python main.py                          interactive window
  python main.py --compare                headless table, no pygame needed
  python main.py --screenshot out.png --algo "A*" --step end     headless image
"""
import argparse
import os


def parse():
    p = argparse.ArgumentParser(description="Search algorithm visualizer")
    p.add_argument("--size", type=int, default=12, help="maze cells per side")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--braid", type=float, default=0.10, help="0 = one route, higher = more loops")
    p.add_argument("--mud", type=float, default=0.0, help="fraction of cells that cost 5 instead of 1")
    p.add_argument("--generator", default="backtracker")
    p.add_argument("--algo", default="BFS")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--screenshot", metavar="FILE")
    p.add_argument("--step", default="end", help="step number or 'end' (for --screenshot)")
    return p.parse_args()


def main():
    a = parse()
    if a.compare:
        from envs.grid_maze import GENERATORS
        from analysis import compare, format_table
        problem = GENERATORS[a.generator](a.size, a.size, a.seed, a.braid, a.mud)
        print(f"{a.generator} size={a.size} seed={a.seed} braid={a.braid} mud={a.mud}")
        print(format_table(compare(problem)))
        return

    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    from ui.player import Player
    player = Player(a.generator, a.size, a.seed, a.algo, a.braid, a.mud)
    if a.screenshot:
        import pygame
        player.index = player.last_index if a.step == "end" else min(int(a.step), player.last_index)
        surf = pygame.Surface(player.window_size())
        player.draw(surf, blink=True)
        pygame.image.save(surf, a.screenshot)
        print("saved", a.screenshot)
    else:
        player.run()


if __name__ == "__main__":
    main()
