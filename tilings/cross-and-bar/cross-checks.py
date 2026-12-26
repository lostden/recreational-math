"""Local checks for the X and bar proof submitted by Manas Agarwal.
OpenAI Codex helped develop the proof and write and run these checks.

Run with Python 3 (without -O). No libraries need to be installed.
The tests below check the local steps. The topological argument is
in the attached note and does not depend on computation.
"""

from collections import Counter

# Construct the oriented exposed sides of the five cells. Cancel
# edges that occur in both directions, then trace the boundary.
cross = {(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)}
rim = set()
for x, y in cross:
    corners = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1), (x, y)]
    for p, q in zip(corners, corners[1:]):
        if (q, p) in rim:
            rim.remove((q, p))
        else:
            rim.add((p, q))
next_point = dict(rim)
assert len(rim) == len(next_point) == 12
origin = (0, -1)
p = origin
d = []
while True:
    q = next_point[p]
    d.append((q[0] - p[0], q[1] - p[1]))
    p = q
    if p == origin:
        break
assert len(d) == 12
turns = [x * v - y * u for (x, y), (u, v) in zip(d, d[1:] + d[:1])]
assert set(turns) == {-1, 1}
assert all((turns * 2)[i : i + 3].count(-1) == 1 for i in range(12))


# Two facing intervals on the two ends of a bundle are read in
# opposite cyclic orders. Corresponding signs must be opposite.
def can_match(start, length):
    target = [(-x, -y) for x, y in (d * 2)[start : start + length][::-1]]
    return any((d * 2)[j : j + length] == target for j in range(12))


limits = [max(t for t in range(1, 13) if can_match(j, t)) for j in range(12)]
print("Longest bundle from each starting side", limits)
assert max(limits) == 3
assert all(min(limits[(j + 4 * r) % 12] for r in range(3)) < 3 for j in range(12))

# For each possible starting mark, try all partitions of the twelve
# marks. An S occupies one mark going to a star. A B of length t
# represents an ordinary bundle of t parallel edges. We allow
# independent choices at the far ends, a relaxation of planarity.
counts = Counter()


def check(start, used, types):
    if used == 12:
        degree = len(types)
        stars = types.count("S")
        switches = sum(a != b for a, b in zip(types, types[1:] + types[:1]))
        assert 2 * (degree - 4) >= switches
        counts[degree, stars, switches] += 1
        return
    check(start, used + 1, types + "S")
    for t in range(1, min(12 - used, limits[(start + used) % 12]) + 1):
        check(start, used + t, types + "B")


for start in range(12):
    check(start, 0, "")
print("Marked partitions checked", sum(counts.values()))
print("Minimum degree", min(key[0] for key in counts))
print("All local inequalities passed.")


# One semi-infinite strip of width 3n. Yield the finite part and
# just enough bars in each vertical tail to check a test window.
def sample(n, s, height):
    for y in range(s):
        for j in range(3):
            yield [(j * n + i, y) for i in range(n)]
    yield [(n + x, s + 1 + y) for x, y in sorted(cross)]
    for j in (0, n + 1):
        yield [(j + i, s) for i in range(n)]
    for x in range(3 * n):
        first = s + (3 if x == n else 2 if abs(x - n) == 1 else 1 if x <= 2 * n else 0)
        for y in range(first, height, n):
            yield [(x, y + i) for i in range(n)]


def shape(tile):
    a, b = map(min, zip(*tile))
    return frozenset((x - a, y - b) for x, y in tile)


def verify_strip(n, s, height):
    allowed = [
        shape(cross),
        frozenset((i, 0) for i in range(n)),
        frozenset((0, i) for i in range(n)),
    ]
    seen = set()
    marked = []
    for tile in sample(n, s, height):
        assert len(set(tile)) == len(tile) and shape(tile) in allowed
        assert seen.isdisjoint(tile)
        assert all(0 <= x < 3 * n and y >= 0 for x, y in tile)
        seen.update(tile)
        if shape(tile) == shape(cross):
            marked.extend(tile)
    assert len(marked) == 5 and (n, s) in marked
    assert all((x, y) in seen for y in range(height) for x in range(3 * n))


for n in range(4, 21):
    for s in range(16):
        verify_strip(n, s, 47)
print("All 272 sample strips passed.")
