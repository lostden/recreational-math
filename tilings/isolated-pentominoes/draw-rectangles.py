"""Draw the V/I and T/L tilings from the placement data. Requires Pillow."""

import csv
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK = "#0b1c32"
GOLD = "#ffbb49"
COLOURS = ("#46d6bf", "#488de5", "#9bead2", "#1a9caa", "#779ffa", "#76dce5")


def draw(pair, scale=24, frame=None):
    grid = {}
    fills = {}
    with (HERE / "isolated-pentomino-placements.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            if row["pair"] != pair:
                continue
            w, h = int(row["width"]), int(row["height"])
            tile = int(row["piece"])
            cells = [(int(row[f"x{i}"]), int(row[f"y{i}"])) for i in range(1, 6)]
            neighbours = {grid.get((x + dx, y + dy)) for x, y in cells
                          for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]}
            used = {fills[t] for t in neighbours if t is not None}
            if row["isolated"] == "1":
                fills[tile] = GOLD
            else:
                fills[tile] = next(c for c in COLOURS if c not in used)
            for x, y in cells:
                assert 0 <= x < w and 0 <= y < h and (x, y) not in grid
                grid[x, y] = tile

    assert len(grid) == w * h
    width, height = frame or ((w + 1) * scale, (h + 1) * scale)
    x0, y0 = (width - w * scale) // 2, (height - h * scale) // 2
    assert min(x0, y0) >= 0
    image = Image.new("RGB", (width, height), INK)
    pen = ImageDraw.Draw(image)
    # Leave ink along the perimeter of each piece, never between its own cells.
    for (x, y), t in grid.items():
        u, v = x0 + x * scale, y0 + y * scale
        left = u + (grid.get((x - 1, y)) != t)
        top = v + (grid.get((x, y - 1)) != t)
        right = u + scale - 1 - (grid.get((x + 1, y)) != t)
        bottom = v + scale - 1 - (grid.get((x, y + 1)) != t)
        pen.rectangle((left, top, right, bottom), fill=fills[t])
    return image


if __name__ == "__main__":
    for pair in ("VI", "TL"):
        draw(pair).save(HERE / f"{pair.lower()}.png")
