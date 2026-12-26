"""Check the corner arguments using Python 3.10 or later.
No outside packages, solver or network connection are needed.
Each row says which two tiles to use, how to order the cells and how
far from the first cell to require matching coverage.
"""

import sys
from pathlib import Path
from functools import lru_cache


def readtile(s):
    pts = tuple((int(x), int(y)) for x, y in zip(s[::2], s[1::2]))
    assert len(s) == 2 * len(set(pts))
    return pts


@lru_cache(None)
def through_origin(tile):
    """Distinct translations, rotations and reflections meeting (0,0)."""
    choices = set()
    for sign in [-1, 1]:
        s = [(sign * x, y) for x, y in tile]
        for i in range(4):
            for a, b in s:
                choices.add(tuple(sorted((x - a, y - b) for x, y in s)))
            s = [(-y, x) for x, y in s]
    return sorted(choices)


def rule_out(A, B, r, a, b, cap=None):
    """Return the number of cases visited when the patch is impossible."""
    if b <= 0 or a < 0 or r < 0:
        raise ValueError()
    # Represent a tested cell (x,y) in a (2m+1)-square bit board.
    # A margin of one whole tile on each side prevents wraparound.
    extent = max(
        abs(z) for T in (A, B) for move in through_origin(T) for p in move for z in p
    )
    m = r + extent
    w = 2 * m + 1

    def pos(x, y):
        return (y + m) * w + (x + m)

    z = pos(0, 0)

    def order(x, y):
        return (a * x + b * y, x)

    def choices(S):
        offsets = []
        for T in through_origin(S):
            lo, second = min(order(x, y) for x, y in T)
            pt = tuple(sorted(pos(x, y) for x, y in T))
            offsets.append(((-lo, -second), sum(1 << v for v in pt), pt))
        return offsets

    moves = [choices(A), choices(B)]
    moves.sort(key=len)
    places = [{}, {}]

    def allowed(i, k):
        old = places[k].get(i)
        if old is not None:
            return old
        x, y = i % w - m, i // w - m
        u = order(x, y)
        d = i - z
        # A translated tile must be entirely on or after the first
        # cell in the order. It CAN extend outside the radius-r box.
        L = [
            (mask << d if d >= 0 else mask >> -d, points)
            for lower, mask, points in moves[k]
            if u >= lower
        ]
        places[k][i] = L
        return L

    work = []
    nodes = 0

    def branch(i, k, candidates, X, Y):
        count = len(work)
        d = i - z
        for mask, points in candidates:
            for v in points:
                j = v + d
                if ((X | Y) >> j) & 1:
                    continue
                if abs(j % w - m) <= r and abs(j // w - m) <= r:
                    work.append(j)
            if k == 0:
                found = search(X | mask, Y)
            else:
                found = search(X, Y | mask)
            if found:
                return True
            del work[count:]
        return False

    def search(X, Y):
        nonlocal nodes
        nodes += 1
        if cap and nodes > cap:
            raise TimeoutError
        # Only one layer covers each disputed cell. The other layer
        # must cover it as well, so branch over all its legal covers.
        # If none is available this branch is already impossible.
        diff = X ^ Y
        best = None
        for j in work:
            if not ((diff >> j) & 1):
                continue
            k = (X >> j) & 1
            taken = Y if k else X
            cand = [c for c in allowed(j, k) if taken & c[0] == 0]
            if not cand:
                return False
            if best is None or len(cand) < len(best):
                best = cand
                at = j
                colour = k
                if len(cand) == 1:
                    break
        if best is None:
            return True
        return branch(at, colour, best, X, Y)

    if branch(z, 0, allowed(z, 0), 0, 0):
        return None
    return nodes
