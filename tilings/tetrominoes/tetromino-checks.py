"""Four sixfold replicas. Manas Agarwal, with OpenAI Codex.
Run this file with Python 3.10 or later, without the -O flag.
A cell such as AC is gold on the front and green on the back.
The back uses the front's coordinates. Dots mark cells outside the board.
"""

from itertools import combinations, combinations_with_replacement, product
from collections import Counter

boards = {}
boards["I"] = """
CB CB AB AB AB AB BA BA CA CA CA AA BA BA AC AC AC CC AC AC BC BC BC BC
CB CB BB CC CC CC CC BA AA AA CA AA BA BA CC AC CC CC CC AC AC CB CB CB
BB BB BB AA AA AA AA BA AA AA BC AA AA CC CC BB BB AB BB BB BB BB CB AB
AA CA CA CA CA BA CC CC CC BC BC CA BC CC BB BB CB AB AB CB CB AB AB AB
AA AA BA AA AA BA BA AC CC BC CA CA BC AC AC CB CB BB AB CB BB BB CC CC
AA BA BA BA AA AA BA AC AC AC CA BC BC AC AC CB BB BB BB CB BB BB CC CC
"""

boards["T"] = """
AA BA BA BA CA CA CA CA AA AA BC AA AA AA CA CA CA BB
AA AA CC BA AC BA BA AA AA CC BC CC CC AA BA AB CA BB
AA BB CC AC AC BA BA CC CC CC BC CC CC BA BA AB BB BB
BB BB CC AC CC CC AA AA AA AA BC AA AA BA CA AB CB CB
BB AB CC BB BB CC CC BC CA CA CA AA AA CA CA AB CB CB
AB AB AB BB BB AB AB BC BC CA BC BC BC CA BB BB BB BB
.. .. .. .. .. .. AB AB BC AC BC CC .. .. .. .. .. ..
.. .. .. .. .. .. CB CB CB AC CC CC .. .. .. .. .. ..
.. .. .. .. .. .. CB BB AC AC BC CC .. .. .. .. .. ..
.. .. .. .. .. .. BB BB CB BC BC BC .. .. .. .. .. ..
.. .. .. .. .. .. AB BB CB CB AC AC .. .. .. .. .. ..
.. .. .. .. .. .. AB AB AB CB AC AC .. .. .. .. .. ..
"""

boards["L"] = """
AB BB AB AB AB AB .. .. .. .. .. ..
AB BB BB BB CB CB .. .. .. .. .. ..
AB AB CC AC CB BB .. .. .. .. .. ..
BC BC CC AC CB BB .. .. .. .. .. ..
BC CC CC AC AC BB .. .. .. .. .. ..
BC AC BA BA CA BB .. .. .. .. .. ..
CA AC AC BA CA CA .. .. .. .. .. ..
CA AC CA BA AA CA .. .. .. .. .. ..
CA BC CA AA AA AA .. .. .. .. .. ..
CA BC CA CA BB BB .. .. .. .. .. ..
AA BC AA AA BB BB .. .. .. .. .. ..
AA BC CC AA CB CB .. .. .. .. .. ..
AA CC CC AA BA CB CB BB BB BB AB AB
AA BA CC BA BA BA AA AA BB CC AB AB
BA BA AA AA CA CA AA AA CC CC BB BB
BA AA AA BC CA CA BC BC CC BB BB CB
CC CC BC BC AC AC BC BC AB AB CB CB
CC CC BC AC AC CC CC CC CC AB AB CB
"""

boards["S"] = """
AA AA AA BA AB AB .. .. .. .. .. ..
AA CC BA BA AB BB .. .. .. .. .. ..
CC CC BA CA AB BB .. .. .. .. .. ..
CC AC AC CA CA BB .. .. .. .. .. ..
BC AC AC CA AB BB .. .. .. .. .. ..
BC CA BA BA AB AB .. .. .. .. .. ..
BC CA BA CA AB BB BB CB CB AA AA AA
BC CA BA CA CA CA BB BB CB CB AA CC
AB CA AA AA BC AA AA AA AA BA BA CC
AB BB AA AA BC BC BC CC CC BA BA CC
AB BB BB CA CA AA AA CC CC AC AC CC
AB BB CA CA AA AA BC BC AC AC BB BB
.. .. .. .. .. .. CC BC BC CB BB BB
.. .. .. .. .. .. CC CC AB CB CB CB
.. .. .. .. .. .. CC AB AB BB BB BB
.. .. .. .. .. .. BC AB CC BB CB CB
.. .. .. .. .. .. BC BC CC AC CB CB
.. .. .. .. .. .. BC CC CC AC AC AC
"""




def move_to_origin(U):
    x0, y0 = map(min, zip(*U))
    return frozenset((x - x0, y - y0) for x, y in U)


def rotations(U):
    for _ in range(4):
        yield move_to_origin(U)
        U = [(y, -x) for x, y in U]


def reflect(U):
    return [(-x, y) for x, y in U]


tiles = {
    "O": {(0, 0), (0, 1), (1, 0), (1, 1)},
    "I": {(0, 0), (1, 0), (2, 0), (3, 0)},
    "L": {(0, 0), (0, 1), (0, 2), (1, 2)},
    "S": {(1, 0), (2, 0), (0, 1), (1, 1)},
    "T": {(0, 0), (1, 0), (2, 0), (1, 1)},
}
colors = "ABC"
original = {}
inventory = Counter()
for letter, S in tiles.items():
    for version in rotations(S):
        original[version] = (letter, False)
    if letter in "LS":
        for version in rotations(reflect(S)):
            original[version] = (letter, True)
        pairs = product(colors, repeat=2)
    else:
        pairs = combinations_with_replacement(colors, 2)
    for a, b in pairs:
        inventory[letter, a + b] += 1


def check(name, text):
    rows = [s.split() for s in text.strip().splitlines()]
    assert len({len(row) for row in rows}) == 1
    grid = {
        (x, y): token
        for y, row in enumerate(rows)
        for x, token in enumerate(row)
        if token != ".."
    }
    assert len(grid) == 144
    big = {(i // 6, j // 6) for i, j in grid}
    assert len(big) == 4 and original[move_to_origin(big)][0] == name
    # Recover the tiles using ONLY the front letters.
    missing = set(grid)
    groups = []
    observed = Counter()
    balance = Counter()
    while missing:
        first = min(missing)
        pair = grid[first]
        assert len(pair) == 2 and set(pair) <= set(colors)
        todo = [first]
        piece = set()
        while todo:
            x, y = todo.pop()
            if (x, y) not in missing:
                continue
            assert grid[x, y] == pair
            missing.remove((x, y))
            piece.add((x, y))
            for p in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if p in missing and grid[p][0] == pair[0]:
                    todo.append(p)
        letter, flip = original[move_to_origin(piece)]
        canonical = pair[::-1] if flip else pair
        if letter in "IOT":
            canonical = "".join(sorted(pair))
        observed[letter, canonical] += 1
        for side, ink in enumerate(pair):
            balance[letter, side, ink] += 1
        groups.append((piece, pair, letter))
    assert observed == inventory and len(groups) == 36
    for letter, side, ink in product(tiles, (0, 1), colors):
        assert balance[letter, side, ink] == (3 if letter in "LS" else 2)
    contacts = 0
    for (P, ab, _), (Q, cd, _) in combinations(groups, 2):
        if any(max(abs(i - x), abs(j - y)) == 1 for i, j in P for x, y in Q):
            contacts += 1
            assert ab[0] != cd[0]
    print(name, "OK. Both inventories balanced,", contacts, "front contacts checked.")
    return groups


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O.")
    assert set(boards) == set("ILST")
    for name, diagram in boards.items():
        check(name, diagram)
