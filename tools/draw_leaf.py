"""The 420 kc Herblore leaf: a seven-leaflet weed leaf drawn on the game's own Herblore palettes, pixel by pixel
(each pixel is in or out, no blending), with the game's black outline. Writes herblore.png (25x25, the Stats tab's
icon), herblore_glow.png (its cream silhouette, the colours mapped as the game maps its own icon to its glow) and
herblore_small.png (13x13), and an 8x preview beside the game's own.

    python draw_leaf.py <out dir> [<game sprites dir with 205_0.png 7439_0.png 3196_0.png>]
"""
import math
import sys
from pathlib import Path

from PIL import Image

OUTLINE = (0, 0, 1, 255)
STATS = {'light': (0, 188, 0, 255), 'dark': (9, 108, 2, 255)}
SMALL = {'light': (106, 146, 42, 255), 'dark': (46, 73, 6, 255)}
GLOW_OUTLINE = (208, 208, 142, 255)
GLOW_DARK = (204, 210, 147, 255)
GLOW_LIGHT = [(203, 211, 153, 255), (193, 220, 162, 255), (188, 223, 167, 255)]  # by depth inside the outline


def leaf_cells(size, base, leaflets, stem, sample=4):
    """Each pixel's shade: 'light', 'dark' or None. A pixel is in when most of its sub-samples fall inside a leaflet;
    the half of a leaflet left of its vein (seen from the base) is light, the right half dark."""
    cells = {}
    bx, by = base
    for py in range(size):
        for px in range(size):
            votes = {'light': 0, 'dark': 0}
            for sy in range(sample):
                for sx in range(sample):
                    x = px + (sx + 0.5) / sample
                    y = py + (sy + 0.5) / sample
                    shade = None
                    for angle, length, width in leaflets:
                        a = math.radians(angle)
                        ux, uy = math.sin(a), -math.cos(a)  # along the leaflet, from the base
                        dx, dy = x - bx, y - by
                        t = dx * ux + dy * uy
                        side = dx * -uy + dy * ux  # across: + is the leaflet's right
                        if 0 <= t <= length:
                            f = t / length
                            # Lanceolate: widest a third of the way out, a sharp tip, a narrow neck at the base.
                            half = width * math.sin(math.pi * f ** 1.2)
                            if abs(side) <= half:
                                shade = 'dark' if side > 0 else 'light'
                                break
                    if shade is None and stem:
                        sx0, sy0, sy1 = stem
                        if abs(x - sx0) <= 0.75 and sy0 <= y <= sy1:
                            shade = 'dark'
                    if shade:
                        votes[shade] += 1
            total = votes['light'] + votes['dark']
            if total * 2 > sample * sample:
                cells[(px, py)] = 'light' if votes['light'] >= votes['dark'] else 'dark'
    return cells


def outlined(cells, size):
    """The 4-neighbour outline around the shape, as the game's icons have."""
    ring = set()
    for (x, y) in cells:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < size and 0 <= ny < size and (nx, ny) not in cells:
                ring.add((nx, ny))
    return ring


def paint(size, cells, ring, palette):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for p in ring:
        im.putpixel(p, OUTLINE)
    for p, shade in cells.items():
        im.putpixel(p, palette[shade])
    return im


def glow(size, cells, ring):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for p in ring:
        im.putpixel(p, GLOW_OUTLINE)
    # Depth: steps from the outline, through the shape.
    depth = {p: 1 for p in cells if any(n in ring for n in neighbours(p))}
    frontier = list(depth)
    while frontier:
        nxt = []
        for p in frontier:
            for n in neighbours(p):
                if n in cells and n not in depth:
                    depth[n] = depth[p] + 1
                    nxt.append(n)
        frontier = nxt
    for p, shade in cells.items():
        im.putpixel(p, GLOW_DARK if shade == 'dark' else GLOW_LIGHT[min(depth.get(p, 3), 3) - 1])
    return im


def neighbours(p):
    x, y = p
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))


# (angle from straight up in degrees, length, half width), all from the base where the leaflets meet.
# The proportions of a classic weed leaf (Dylan's reference 11/14): as wide as it is tall, the first pair at about 41
# degrees, the second nearly flat at about 81, a short pair pointing down, and full leaflets.
BIG = [(0, 17.0, 2.5), (-41, 13.9, 2.35), (41, 13.9, 2.35), (-81, 10.9, 1.95), (81, 10.9, 1.95), (-128, 6.6, 1.25),
       (128, 6.6, 1.25)]
SMALL_LEAF = [(0, 8.2, 1.15), (-41, 6.7, 1.1), (41, 6.7, 1.1), (-81, 5.3, 0.95), (81, 5.3, 0.95)]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    big = leaf_cells(25, (12.5, 18.2), BIG, (12.5, 18.2, 23.6))
    big_ring = outlined(big, 25)
    small = leaf_cells(13, (6.5, 9.4), SMALL_LEAF, (6.5, 9.4, 12.4))
    small_ring = outlined(small, 13)
    icons = {
        'herblore.png': paint(25, big, big_ring, STATS),
        'herblore_glow.png': glow(25, big, big_ring),
        'herblore_small.png': paint(13, small, small_ring, SMALL),
    }
    for name, im in icons.items():
        im.save(out / name)
    shown = list(icons.values())
    if len(sys.argv) > 2:
        game = Path(sys.argv[2])
        shown += [Image.open(game / f).convert('RGBA') for f in ('205_0.png', '7439_0.png', '3196_0.png')]
    sheet = Image.new('RGBA', (3 * 216, 216 * (len(shown) // 3)), (40, 40, 40, 255))
    for i, im in enumerate(shown):
        bigger = im.resize((im.width * 8, im.height * 8), Image.NEAREST)
        sheet.paste(bigger, ((i % 3) * 216, (i // 3) * 216), bigger)
    sheet.save(out / 'preview-x8.png')


if __name__ == '__main__':
    main()
