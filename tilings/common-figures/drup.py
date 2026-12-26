"""
A direct CNF encoding of the first-cell argument, with a proof checker
that needs only the Python standard library. The certificate files are
plain strings of integer clauses. To verify one, temporarily assume
every literal of that clause is false and check for a contradiction
by unit propagation, then add the clause. Conclude with an empty clause.
"""

from collections import defaultdict
from pathlib import Path
import sys


def variants(footprint):
    orientations = set()
    for a in (-1, 1):
        for b in (-1, 1):
            for swap in [False, True]:
                s = [(a * x, b * y) for x, y in footprint]
                if swap:
                    s = [(y, x) for x, y in s]
                u, v = min(s)
                orientations.add(tuple(sorted((x - u, y - v) for x, y in s)))
    return sorted(orientations)


def formula(tile, partner, r, a, b):
    # First choose an occupied cell with minimum (ax+by,x) and take
    # this as (0,0). Do not assume anything about the outer boundary.
    assert b > 0
    w = sorted(
        (x, y)
        for x in range(-r, r + 1)
        for y in range(-r, r + 1)
        if (a * x + b * y, x) >= (0, 0)
    )
    # Position variables 1 through len(w).
    top = len(w)
    occ = dict(zip(w, range(1, top + 1)))
    yield [occ[0, 0]]
    for layer in (tile, partner):
        cover = defaultdict(list)
        # Generate all placements covering some tested point, by
        # aligning any one cell of the placement to such a point.
        for s in variants(layer):
            dx, dy = min((a * x + b * y, x) for x, y in s)
            starts = {
                (x - i, y - j)
                for x, y in w
                for i, j in s
                if (a * (x - i) + b * (y - j) + dx, x - i + dy) >= (0, 0)
            }
            for x, y in sorted(starts):
                top += 1
                for i, j in s:
                    cover[x + i, y + j].append(top)
        for p in w:
            choices = cover[p]
            # An occupied point needs a cover in this layer.
            yield [-occ[p]] + choices
            for z in choices:
                yield [-z, occ[p]]
            # No two choices at p may be used. The auxiliary variable
            # "prior" is forced true once an earlier choice is used.
            if len(choices) > 1:
                prior = choices[0]
                for z in choices[1:-1]:
                    top += 1
                    yield [-z, -prior]
                    yield [-prior, top]
                    yield [-z, top]
                    prior = top
                yield [-prior, -choices[-1]]


class Checker:
    """Watched literals for Boolean unit propagation."""

    def __init__(self, n):
        self.units = []
        self.watched = [[] for _ in range(2 * n + 1)]
        self.val = [0] * (2 * n + 1)
        self.n = n

    def add(self, c):
        if len(c) == 1:
            self.units.append(c[0])
        elif c:
            self.watched[c[0]].append(c)
            self.watched[c[1]].append(c)

    def contradiction(self, clause):
        v = self.val
        todo = []
        try:
            for z in self.units + [-q for q in clause]:
                if v[z] < 0:
                    return True
                if v[z] == 0:
                    v[z] = 1
                    v[-z] = -1
                    todo.append(z)
            for literal in todo:
                w = -literal  # false
                group = self.watched[w]
                j = 0
                while j < len(group):
                    c = group[j]
                    if c[0] == w:
                        c[0], c[1] = c[1], c[0]
                    assert c[1] == w
                    z = c[0]
                    if v[z] > 0:
                        j += 1
                        continue
                    for i in range(2, len(c)):
                        if v[c[i]] >= 0:
                            c[1], c[i] = c[i], w
                            self.watched[c[1]].append(c)
                            group[j] = group[-1]
                            group.pop()
                            break
                    else:
                        if v[z] < 0:
                            return True
                        v[z] = 1
                        v[-z] = -1
                        todo.append(z)
                        j += 1
            return False
        finally:
            for z in todo:
                v[z] = v[-z] = 0

    def check(self, lemmas):
        for i, c in enumerate(lemmas):
            if not all(1 <= abs(z) <= self.n for z in c):
                raise ValueError(c)
            if len(set(map(abs, c))) != len(c):
                raise ValueError(c)
            if not self.contradiction(c):
                raise ValueError(("lemma", i, c[:25]))
            if not c:
                return i + 1
            self.add(c)
        raise ValueError("proof did not derive the empty clause")


def verify(clauses, lemmas):
    M = Checker(max(abs(z) for c in clauses for z in c))
    for c in clauses:
        M.add(c)
    return M.check(lemmas)
