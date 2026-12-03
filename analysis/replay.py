"""Export a replay as an animated GIF (needs pillow)."""
import pygame


def export_gif(player, path, frames=50, scale=0.55, fps=10, hold=8):
    from PIL import Image
    last = player._last()
    idxs = sorted({round(i * last / max(1, frames - 1)) for i in range(frames)})
    imgs = []
    surf = pygame.Surface(player.window_size())
    for n, i in enumerate(idxs):
        player.index = i
        player.draw(surf, blink=(n % 2 == 0))
        img = Image.frombytes("RGB", surf.get_size(), pygame.image.tostring(surf, "RGB"))
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
        imgs.append(img)
    imgs += [imgs[-1]] * hold
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0)
