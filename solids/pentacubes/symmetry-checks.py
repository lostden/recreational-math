"""Coordinate checks for two G oddities and another 4Q + 5X example.
Submitted by Manas Agarwal. I used OpenAI Codex to find the examples,
write the programs, and run the checks.

Keep symmetry-coordinates.csv next to this file and run
    python symmetry-checks.py
Use Python 3 without -O. The file has no external dependencies.
"""

from itertools import permutations, product
from pathlib import Path
from collections import Counter, defaultdict
import csv


def normal(P):
    a, b, c = map(min, zip(*P))
    return frozenset((x - a, y - b, z - c) for x, y, z in P)


def apply(P, M):
    i, j, k = M
    return frozenset(tuple(p[abs(r) - 1] * (1 if r > 0 else -1) for r in M) for p in P)


axes = range(1, 4)
allmaps = {
    tuple(i * s for i, s in zip(order, d))
    for order in permutations(axes)
    for d in product([-1, 1], repeat=3)
}


def proper(M):
    rev = sum(abs(a) > abs(b) for j, a in enumerate(M) for b in M[j + 1 :])
    a, b, c = M
    return a * b * c * (-1) ** rev == 6


G = {(0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1), (2, 1, 1)}
Q = {(a, b, 0) for a, b in product([0, 1], repeat=2)}
X = {(a, b, 0) for a, b in product([-1, 0, 1], repeat=2) if a * b == 0}
moves = {
    k: {normal(apply(T, M)) for M in allmaps if proper(M)}
    for k, T in (("G", G), ("Q", Q), ("X", X))
}
assert len(moves["G"]) == 12 and normal(apply(G, (-1, 2, 3))) not in moves["G"]


def flood(U, start):
    assert start in U
    q = [start]
    seen = {start}
    for p in q:
        for i in range(3):
            for d in [-1, 1]:
                r = p[:i] + (p[i] + d,) + p[i + 1 :]
                if r in U and r not in seen:
                    q.append(r)
                    seen.add(r)
    return seen


def verify(label, rows):
    if label in ("CF6", "BBC2"):
        inventory = {"G": 63}
        expected = 315
    else:
        assert label == "4Q5X"
        inventory = {"Q": 148, "X": 153}
        expected = 1357
    tiles = defaultdict(list)
    names = {}
    for _, ID, t, x, y, z in rows:
        i = int(ID)
        assert names.setdefault(i, t) == t
        tiles[i].append((int(x), int(y), int(z)))
    assert Counter(names.values()) == inventory and len(tiles) % 2 == 1
    assert sorted(tiles) == list(range(1, len(tiles) + 1))
    solid = set()
    for i, V in tiles.items():
        assert len(V) == len(set(V))
        assert normal(V) in moves[names[i]]
        assert solid.isdisjoint(V)
        solid.update(V)
    assert len(solid) == expected and flood(solid, (0, 0, 0)) == solid
    sym = {M for M in allmaps if apply(solid, M) == solid}
    r = max(max(map(abs, p)) for p in solid)
    empty = set(product(range(-r - 1, r + 2), repeat=3)) - solid
    enclosed = empty - flood(empty, (r + 1, r + 1, r + 1))
    if label == "CF6":
        target = {M for M in allmaps if min(M) > 0 or max(M) < 0}
        assert len(sym) == 12 and sym == target and len(enclosed) == 20
        # Cycle, half-turn about (1,-1,0), inversion. The first and
        # third alone generate H12.
        assert {(2, 3, 1), (-2, -1, -3), (-1, -2, -3)} <= sym
    elif label == "BBC2":
        assert sym == {M for M in allmaps if abs(M[2]) == 3}
        assert len(sym) == 16 and len(enclosed) == 32
        assert {(-2, 1, 3), (1, 2, -3), (-1, 2, 3), (1, -2, 3), (2, 1, 3)} <= sym
        # BFF8 uses the three coordinate half-turns and an improper
        # quarter-turn about z.
        assert {(1, -2, -3), (-1, 2, -3), (-1, -2, 3), (-2, 1, -3)} <= sym
    else:
        assert sym == allmaps and not enclosed
    print(
        label,
        len(tiles),
        "tiles",
        len(solid),
        "cells",
        len(sym),
        "symmetries",
        len(enclosed),
        "enclosed empty cells",
    )
    print(
        "Counts per horizontal layer",
        *[sum(p[2] == z for p in solid) for z in range(-r, r + 1)]
    )
    return {p: i for i, P in tiles.items() for p in P}


def main():
    if not __debug__:
        raise RuntimeError("Run without -O.")
    path = Path(__file__).with_name("symmetry-coordinates.csv")
    with path.open(newline="") as f:
        rows = csv.reader(f)
        assert next(rows) == ["figure", "tile", "piece", "x", "y", "z"]
        bins = defaultdict(list)
        for r in rows:
            bins[r[0]].append(r)
    assert set(bins) == {"CF6", "BBC2", "4Q5X"}
    return {k: verify(k, v) for k, v in bins.items()}


if __name__ == "__main__":
    main()
