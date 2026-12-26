"""The three-color Vee-21 problem. Standard Python 3, without -O.
Submitted by Manas Agarwal. OpenAI Codex did the search,
wrote this program and ran the checks.

A board is eight lines of B (blue), G (green), P (pink), and one dot.
Each edge-connected patch of one color is necessarily a single piece.
The seven reference boards are recorded as color data from the gallery
at https://gamepuzzles.com/3color.htm, read across and then down.
"""

from itertools import combinations

# The gallery uses two different boundary patterns. Record the common
# top three rows, bottom three rows and each pair of middle rows.
TOP = ("BBPPGGBB", "PBGPBGPB", "PPGGBBPP")
BOT = ("PPGGBGPP", "GPBGPGGB", "GGBBPPBB")
TOP2 = ("GGPPBBGG", "PGBPGBPG", "PPBBGGPP")
BOT2 = ("PPBBGGPP", "BPGPPBBG", "BBGGPBGG")
GALLERY = (
    TOP + ("GGBPP.GG", "GBBPBBPG") + BOT,
    TOP2 + ("BBGPP.BB", "BGGBPGBP") + BOT2,
    TOP + ("GBBPP.GG", "GGBPBBPG") + BOT,
    TOP2 + ("BGGPPBB.", "BBGBPGBP") + BOT2,
    TOP2 + ("BGGPP.BB", "BBGBPGBP") + BOT2,
    TOP2 + ("BBGPPBB.", "BGGBPGBP") + BOT2,
    TOP2 + ("BGGPP.BB", "BBGBPGPB") + BOT2,
)


def key(rows):
    # Try each square symmetry, renaming colors by first occurrence.
    orbit = []
    for flip in range(2):
        b = rows if flip == 0 else rows[::-1]
        for _ in range(4):
            b = tuple("".join(row) for row in zip(*b[::-1]))
            colors = {".": "."}
            orbit.append(
                "".join(
                    colors.setdefault(x, str(len(colors))) for row in b for x in row
                )
            )
    return min(orbit)


def check(rows):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    flat = "".join(rows)
    assert flat.count(".") == 1 and all(flat.count(c) == 21 for c in "BGP")
    groups = []
    for c in "BGP":
        cells = {(i % 8, i // 8) for i, v in enumerate(flat) if v == c}
        parts = 0
        while cells:
            todo = [cells.pop()]
            for x, y in todo:
                for p in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                    if p in cells:
                        cells.remove(p)
                        todo.append(p)
            assert len(todo) == 3
            x, y = zip(*todo)
            assert max(x) - min(x) == max(y) - min(y) == 1
            groups.append((c, todo))
            parts += 1
        assert parts == 7
    contacts = []
    for (c, U), (d, V) in combinations(groups, 2):
        if c == d:
            for x, y in U:
                for u, v in V:
                    if abs(x - u) == abs(y - v) == 1:
                        contacts.append((c, max(x, u), max(y, v)))
    assert len(contacts) == 1, contacts
    return contacts[0]


ENTRY = TOP2 + ("BBGPP.BB", "BGGBPGPB") + BOT2


def one(x, y):
    return 1 << (8 * y + x) if 0 <= x < 8 and 0 <= y < 8 else 0


def mask(cells):
    out = 0
    for x, y in cells:
        out |= one(x, y)
    return out


def solve():
    # Index the four possible V pieces in each two-by-two square
    # by their first cell in reading order.
    options = [[] for _ in range(64)]
    for x in range(7):
        for y in range(7):
            square = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
            for missing in square:
                tile = square - {missing}
                t = mask(tile)
                sides = mask(
                    (i + dx, j + dy)
                    for i, j in tile
                    for dx, dy in [(1, 0), (-1, 0), (0, -1), (0, 1)]
                )
                diagonals = [
                    one(i + dx, j + dy)
                    for i, j in tile
                    for dx in [-1, 1]
                    for dy in [-1, 1]
                ]
                first = (t & -t).bit_length() - 1
                options[first].append((t, sides, diagonals))
    used = [0, 0, 0]
    result = set()

    def visit(free, touches, ncolors):
        if free == 0:
            flat = "".join(
                next(("BGP"[i] for i in range(3) if used[i] & (1 << j)), ".")
                for j in range(64)
            )
            rows = tuple(flat[k : k + 8] for k in range(0, 64, 8))
            check(rows)
            assert touches == 1
            result.add(key(rows))
            return
        first = (free & -free).bit_length() - 1
        for t, sides, diagonals in options[first]:
            if free & t != t:
                continue
            # Colors are introduced in order. All three eventually
            # have 21 cells, since the 63 filled cells must fit.
            for i in range(min(3, ncolors + 1)):
                prior = used[i]
                if prior.bit_count() == 21 or prior & sides:
                    continue
                contacts = touches + sum(bool(a & prior) for a in diagonals)
                if contacts > 1:
                    continue
                used[i] |= t
                visit(free ^ t, contacts, max(ncolors, i + 1))
                used[i] = prior

    # Every possible hole can be moved to 0 <= y <= x <= 3.
    full = (1 << 64) - 1
    for x in range(4):
        for y in range(x + 1):
            visit(full ^ one(x, y), 0, 0)
    return result


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    print("New drawing, from the top")
    print(*ENTRY, sep="\n")
    assert check(ENTRY) == ("B", 2, 3)
    print("One blue contact at (2,3) measured from the upper left.")
    for b in GALLERY:
        check(b)
    old = set(map(key, GALLERY))
    assert len(old) == 7 and key(ENTRY) not in old
    assert sum(x != y for a, b in zip(ENTRY, GALLERY[1]) for x, y in zip(a, b)) == 2
    solutions = solve()
    assert solutions == old | {key(ENTRY)}
    print("The seven gallery boards and this one exhaust the eight classes.")


if __name__ == "__main__":
    main()
