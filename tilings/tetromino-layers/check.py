"""Check the six 6 by 6 tetromino layers. Run with Python 3.10 or newer.
Manas Agarwal with OpenAI Codex, 28 December 2026. MIT license.
All the data are at the end of this file. No other files are needed.
"""
from collections import Counter
from itertools import combinations, product


def require(cond, message):
    if not cond:
        raise ValueError(message)


def regions(cells):
    remaining = set(cells)
    sizes = []
    while remaining:
        stack = [remaining.pop()]
        size = 0
        while stack:
            x, y = stack.pop()
            size += 1
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p in remaining:
                    stack.append(p)
                    remaining.remove(p)
        sizes.append(size)
    return sorted(sizes)


def key(colored):
    """Turn or flip the whole piece, preserving the mark on each square."""
    options = []
    points = list(colored)
    for _ in range(4):
        for sign in (1, -1):
            u = min(sign*x for x, y, m in points)
            v = min(y for x, y, m in points)
            options.append(tuple(sorted((sign*x - u, y - v, m) for x, y, m in points)))
        points = [(y, -x, m) for x, y, m in points]
    return min(options)


def inventory():
    # Four connected squares always fit within a 4 by 4 box.
    found = set()
    for cells in combinations(product(range(4), repeat=2), 4):
        if regions(cells) != [4]:
            continue
        for bits in product((0, 1), repeat=4):
            found.add(key((x, y, m) for (x, y), m in zip(cells, bits)))
    require(len(found) == 54, "unexpected inventory")
    require(Counter(sum(m for x, y, m in p) for p in found)
            == {0: 5, 1: 12, 2: 20, 3: 12, 4: 5}, "incorrect distribution")
    return found


def check(text, wanted):
    title, *lines = text.strip().splitlines()
    require(len(lines) == 13 and lines[6] == '', "expected mask and six layers")
    mask = lines[:6]
    require(all(len(row) == 6 and set(row) <= set('.o') for row in mask), "bad mask")
    board = set(product(range(6), repeat=2))
    holes = {(x, y) for x, y in board if mask[y][x] == 'o'}
    require(len(holes) == 18, "wrong number of holes")
    data = [row.split() for row in lines[7:]]
    require(all(len(row) == 6 for row in data), "a layer is missing")
    placed = []
    for layer in zip(*data):
        require(all(len(row) == 6 for row in layer), "bad width")
        require(set(''.join(layer)) == set('ABCDEFGHI'), "bad piece labels")
        for letter in 'ABCDEFGHI':
            cells = [(x, y) for x, y in board if layer[y][x] == letter]
            require(regions(cells) == [4], "piece is disconnected or has wrong area")
            placed.append(key((x, y, int((x, y) in holes)) for x, y in cells))
    require(Counter(placed) == Counter(wanted), "missing or repeated piece")
    if title == "Three regions":
        require(len(regions(holes)) + len(regions(board-holes)) == 3, title)
    if title == "Four regions":
        require(len(regions(holes)) + len(regions(board-holes)) == 4, title)
    if title == "Half-turn complement":
        require({(5-x, 5-y) for x, y in holes} == board-holes, title)
    if title == "Half-turn symmetry":
        require({(5-x, 5-y) for x, y in holes} == holes, title)
    print(title, "verified. All 54 pieces once, 18 common holes.")
    print("Regions of holes", regions(holes), "regions of solids", regions(board-holes))


# Each o denotes a hole in all layers. The six blocks below the mask
# give the piece labels within layers 1 through 6, from left to right.
DATA = [

"""
Half-turn complement
..o.o.
..o..o
...o.o
.o.ooo
.oo.oo
o.o.oo

AAAABB AAABBB ABBCCC AABBBB ABBCDD AABBBC
CCCBBD ACCDBE AABBDC AACCCC ABCCED ADEEBC
ECFDDD CCDDEE AEEDDF DEFFFG ABFCED ADDEEC
EEFFFG FFFDGE GEEDHF DEHFGG AFFFEG FFDGGC
EHHGGG FHIIGG GIIIHF DEHIIG HHIIEG FHHGII
HHIIII HHHIIG GGIHHF DEHHII HHIIGG FHHGII
""",
"""
Another stack
o.oo..
oo.o.o
ooo.oo
.oo...
.oo..o
.o....

AAAABB AAABCC ABBCCD AAABCC AABBBC AAABBB
CCCBBD ADBBCC ABCCDD DEABBC AABDDC CADDEB
CEEFDD DDBEEF ABEEDF DEFBGC EEFDDC CCCDEE
EEFFFD GDEEFF AGEHHF DEFFGH EFFGHC FGGDEH
GGHHHH GGHIIF GGEHHF DEFGGH EFIGHH FGGIHH
GGIIII GHHHII GIIIIF IIIIHH IIIGGH FFIIIH
""",
]

if __name__ == "__main__":
    wanted = inventory()
    for puzzle in DATA:
        check(puzzle, wanted)
