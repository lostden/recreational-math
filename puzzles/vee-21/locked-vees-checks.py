"""Exact checks for the 40 and 37 hole arrangements in Kadon's Vee-21 puzzle.
Submitted by Manas Agarwal. OpenAI Codex found the arrangements,
developed the proof, wrote this checker and ran it.
No packages. Use Python 3 without -O.

Read x to the right and y downwards on a 40 by 40 board.
Each entry is (x, y, missing cell, color) for a two by two block.
The four local cells are 0,1 on the first row and 2,3 on the second.
Only H in the 40 hole arrangement is parallel to the board.
A key uAB means the normal points from A to B in direction u.
For u, sort contact endpoints by dot product with v and use one
weight per distinct value. For v do the same with u. A period is
a stationary wall. R, L, D, U are unit directions on the page.
"""

from fractions import Fraction
from itertools import combinations, product

FORTY = (
    {
        "A": (6, 5, 1, "B"),
        "B": (13, 4, 1, "P"),
        "C": (7, 12, 0, "G"),
        "D": (20, 3, 1, "B"),
        "E": (8, 19, 0, "B"),
        "F": (27, 2, 0, "P"),
        "G": (9, 26, 0, "P"),
        "H": (30, 0, 2, "G"),
    },
    {
        "uAB": (1, 25),
        "uAC": (5, 1),
        "uBD": (1, 25),
        "uCE": (5, 1),
        "uDF": (1, 25),
        "uEG": (5, 1),
        "vAC": (1, 1),
        "vBA": (17, 9),
        "vBC": (4, 2),
        "vCE": (1, 7),
        "vDB": (21, 11),
        "vEG": (3, 5),
        "vFD": (27, 5),
    },
    [
        (".A", 0, 13, "R", 200),
        (".G", 11, 40, "U", 50),
        (".H", 40, 0, "L", 84),
        (".H", 40, 10, "L", 116),
        (".H", 30, 0, "D", 1),
        (".H", 40, 0, "D", 49),
        ("FH", 31, 5, "U", 50),
        ("FH", 35, 8, "R", 200),
    ],
)
THIRTY_SEVEN = (
    {
        "A": (6, 19, 3, "B"),
        "B": (14, 0, 3, "B"),
        "C": (32, 26, 2, "P"),
        "D": (28, 23, 1, "G"),
        "E": (21, 24, 1, "B"),
        "F": (14, 25, 1, "P"),
        "G": (7, 26, 1, "G"),
        "H": (16, 14, 1, "G"),
        "I": (15, 7, 3, "P"),
    },
    {
        "uAF": (7, 2),
        "uAG": (1, 10),
        "uBI": (1, 14),
        "uDC": (4, 19, 3),
        "uED": (20, 6),
        "uFE": (10, 1),
        "uGF": (1, 1),
        "uHE": (14, 1),
        "uIH": (1, 14),
        "vAG": (2, 1),
        "vBI": (11, 9),
        "vCD": (6, 1),
        "vDE": (6, 1),
        "vEF": (6, 1),
        "vFG": (4, 5),
        "vHA": (15, 3),
        "vHF": (1, 1),
        "vIH": (16, 4),
    },
    [
        (".A", 0, 27, "R", 125),
        (".B", 14, 0, "D", 125),
        (".C", 40, 32, "L", 125),
        (".C", 34, 40, "U", 50),
        (".G", 9, 40, "U", 75),
    ],
)


u = (4, 3)
v = (-3, 4)
directions = {"R": (1, 0), "L": (-1, 0), "U": (0, -1), "D": (0, 1)}


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def minus(a, b):
    return (a[0] - b[0], a[1] - b[1])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cells(entry, straight):
    x, y, k, _ = entry
    f, g = ((5, 0), (0, 5)) if straight else (u, v)
    result = []
    for h in range(4):
        if h == k:
            continue
        a = (x, y)
        if h % 2:
            a = add(a, f)
        if h // 2:
            a = add(a, g)
        result.append(frozenset((a, add(a, f), add(a, g), add(add(a, f), g))))
    return result


def separated(P, Q, strict):
    # All the cell edges are parallel to one of these four axes.
    for a in (u, v, (1, 0), (0, 1)):
        X = [dot(a, p) for p in P]
        Y = [dot(a, q) for q in Q]
        gap = max(min(Y) - max(X), min(X) - max(Y))
        if gap > 0 or (gap == 0 and not strict):
            return True
    return False


def rank(rows):
    basis = {}
    for row in rows:
        r = list(map(Fraction, row))
        for j in range(len(r)):
            if not r[j]:
                continue
            if j not in basis:
                basis[j] = [t / r[j] for t in r]
                break
            r = [a - r[j] * b for a, b in zip(r, basis[j])]
    return len(basis)


def verify(case, holes):
    pieces, joins, points = case
    grid = {c: cells(t, holes == 40 and c == "H") for c, t in pieces.items()}
    order = sorted(pieces)
    assert len(order) * 3 + holes == 64
    assert all(0 <= d <= 40 for T in grid.values() for P in T for p in P for d in p)
    assert all(len(T) == 3 for T in grid.values())
    for i, j in combinations(order, 2):
        same = pieces[i][-1] == pieces[j][-1]
        assert all(separated(A, B, same) for A in grid[i] for B in grid[j])
    rows = []
    weights = []

    def contact(pair, n, z, w):
        # Relative normal velocity at z is a linear combination of
        # the three velocity coefficients of each of the two pieces.
        a, b = n
        x, y = z
        r = [0] * (3 * len(order))
        for j, s in zip(pair, (-1, 1)):
            if j == ".":
                continue
            k = order.index(j) * 3
            r[k : k + 3] = [s * a, s * b, s * (x * b - y * a)]
        assert w > 0
        weights.append(w)
        rows.append(r)

    for label, W in joins.items():
        t, i, j = label
        n, tangent = (u, v) if t == "u" else (v, u)
        found = {}
        for P, Q in product(grid[i], grid[j]):
            shared = P & Q
            if len(shared) != 2:
                continue
            # Congruent unit squares on either side of a full common edge.
            if {add(a, n) for a in P} != Q:
                continue
            for z in shared:
                found[dot(tangent, z)] = z
        assert len(found) == len(W) >= 2
        for key, w in zip(sorted(found), W):
            contact(i + j, n, found[key], w)
    for label, x, y, face, w in points:
        i, j = label
        z = (x, y)
        n = directions[face]
        if i == ".":
            assert any(z in P for P in grid[j])
            assert dot(n, z) == min(dot(n, a) for a in product([0, 40], repeat=2))
        else:
            # The corner of F lies strictly inside a side of H.
            # F is entirely on the exterior side of the supporting
            # line for its incident cell, with one exposed vertex.
            adjacent = [P for P in grid[i] if z in P]
            assert adjacent
            assert all(dot(n, a) < dot(n, z) for P in adjacent for a in P if a != z)

            def interior(P):
                edge = [p for p in P if dot(n, p) == dot(n, z)]
                return (
                    len(edge) == 2
                    and min(dot(n, p) for p in P) == dot(n, z)
                    and dot(minus(edge[0], z), minus(edge[1], z)) < 0
                )

            assert any(interior(Q) for Q in grid[j])
        contact(label, n, z, w)

    assert all(sum(a * w for a, w in zip(c, weights)) == 0 for c in zip(*rows))
    r = rank(rows)
    assert r == 3 * len(order)
    print(holes, "holes,", len(order), "pieces,", len(rows), "contacts tested, rank", r)
    print("All weights positive. Weighted sum identically zero.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    verify(FORTY, 40)
    verify(THIRTY_SEVEN, 37)
