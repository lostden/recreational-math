"""The minimum mutual lockout in Interplay, submitted by Manas Agarwal.
I used OpenAI Codex for the search, proof, enumeration and checks.

Use Python 3.10 or later without -O. The default checks the two examples,
all listed minimal blockers, every pair and the counts. The extra option
--complete proves that no blocker is missing from the list. That option
uses the python-sat package (CaDiCaL 1.9.5) and may take several minutes.
No third-party package is needed to check the examples or the counts
conditional on the included list.
"""

from sys import argv
from collections import Counter
from functools import lru_cache
from itertools import combinations, product

red = "..HH.P.P....PP...S...HSP......P.S.P..S....P....PP"
yellow = red[::-1]
fullred = "..HH.P.P....PP...S...HSP......P.S.P..S....P.H..PP"
fullyellow = fullred[::-1]
patterns = ("PPHPP", "PHPHP", "PHHHP")  # H denotes a cylinder position in an attack.


def windows():
    for x, y in product(range(7), repeat=2):
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            if 0 <= x + 4 * dx < 7 and 0 <= y + 4 * dy < 7:
                yield tuple(x + 7 * y + i * (dx + 7 * dy) for i in range(5))


lines = tuple(windows())


def blocks(board):
    # In a defending board, H is a hollow. Only a solid stops either piece.
    return all(
        any(board[i] in ("S", t) for i, t in zip(row, pattern))
        for row in lines
        for pattern in patterns
    )


def legal(A, B):
    for T in (A, B):
        assert len(T) == 49 and set(T) <= set(".PHS")
        assert T.count("P") <= 10 and T.count("H") <= 4 and T.count("S") <= 4
        assert blocks(T)
    assert all(a == "." or b == "." or {a, b} == {"P", "H"} for a, b in zip(A, B))


def minimal(T):
    # Each piece must be the unique blocker of some attack.
    essential = set()
    for row in lines:
        for pattern in patterns:
            ids = [i for i, t in zip(row, pattern) if T[i] in ("S", t)]
            assert ids
            if len(ids) == 1:
                essential.add(ids[0])
    return len(essential) == size(T)


def complete(single):
    from pysat.solvers import Solver
    from pysat.card import CardEnc, EncType

    P, H, S = [list(range(a, a + 49)) for a in (1, 50, 99)]
    clauses = []
    for k in range(49):
        for a, b in combinations((P[k], H[k], S[k]), 2):
            clauses.append([-a, -b])
    for row in lines:
        for pat in patterns:
            clauses.append(
                [S[i] for i in row]
                + [(P if t == "P" else H)[i] for i, t in zip(row, pat)]
            )
    top = 147
    for v, n in ((S, 4), (H, 4), (P, 10)):
        cnf = CardEnc.atmost(v, bound=n, top_id=top, encoding=EncType.totalizer)
        clauses += cnf.clauses
        top = cnf.nv
    # Exclude every known blocker and every board containing one.
    for A in sorted(single):
        clauses.append(
            [-{"P": P, "H": H, "S": S}[t][i] for i, t in enumerate(A) if t != "."]
        )
    with Solver(name="cadical195", bootstrap_with=clauses) as sat:
        assert sat.solve() is False
    print("No other minimal blocker exists.")


def size(s):
    return 49 - s.count(".")


@lru_cache(None)
def sym(s):
    T = []
    for _ in range(4):
        T.append(s)
        T.append("".join(s[x * 7 + y] for y in range(7) for x in range(7)))
        s = "".join(s[7 * (6 - x) + y] for y in range(7) for x in range(7))
    return tuple(T)


def masks(s):
    # The peg and cylinder slots occupied by a single color.
    return tuple(sum(1 << i for i, t in enumerate(s) if t in z) for z in ("PS", "HS"))


def fit(m, n):
    return not (m[0] & n[0] or m[1] & n[1])


def normal(a, b):
    return min(zip(sym(a), sym(b)))


def orbits(pairs):
    # All pair sets passed here have already been reduced by board symmetries.
    labeled = sum(len(set(zip(sym(a), sym(b)))) for a, b in pairs)
    unlabeled = len({min((a, b), normal(b, a)) for a, b in pairs})
    return labeled, len(pairs), unlabeled


@lru_cache(None)
def pad(s):
    # Every recorded minimal board already uses all four solids.
    assert s.count("S") == 4
    empty = [k for k, t in enumerate(s) if t == "."]
    out = []
    for pegs in combinations(empty, 10 - s.count("P")):
        for rings in combinations([i for i in empty if i not in pegs], 4 - s.count("H")):
            T = list(s)
            for i in pegs:
                T[i] = "P"
            for i in rings:
                T[i] = "H"
            a = "".join(T)
            out.append((a, masks(a)))
    return out


def audit():
    if not __debug__:
        raise RuntimeError("Run without -O.")
    assert len(lines) == len(set(lines)) == 60
    for A, B, n in [(red, yellow, 17), (fullred, fullyellow, 18)]:
        legal(A, B)
        assert size(A) == size(B) == n and A.count("P") == 10 and A.count("S") == 4
        assert all(u == "." or v == "." for u, v in zip(A, B))
    assert red[44] == "." and red[:44] + "H" + red[45:] == fullred
    print("Both diagrams block all 180 attacks per player.")
    assert len(reps) == 773 and all(min(sym(s)) == s for s in reps)
    single = {z for s in reps for z in sym(s)}
    assert len(single) == 6184
    for s in single:
        assert len(s) == 49 and set(s) <= set(".PHS") and s.count("S") == 4
        assert s.count("P") <= 10 and s.count("H") <= 4 and minimal(s)
    print(
        "One-color counts by (pegs, hollows)",
        sorted(Counter((s.count("P"), s.count("H")) for s in single).items()),
    )
    if "--complete" in argv:
        complete(single)
    choices = [(b, masks(b)) for b in sorted(single)]
    short = set()
    for a in reps:
        x = masks(a)
        for b, y in choices:
            if fit(x, y):
                short.add(normal(a, b))
    best = min(size(a) + size(b) for a, b in short)
    optimum = {(a, b) for a, b in short if size(a) + size(b) == best}
    balanced = {(a, b) for a, b in optimum if size(a) == size(b)}
    print("Minimum", best)
    print(
        "Counts in the order labeled, modulo board symmetries, also modulo swapping colors"
    )
    print("Minimum pairs", orbits(optimum))
    print("Minimum pairs with equal pieces", orbits(balanced))
    print("Minimum pairs with 16 and 18 pieces", orbits(optimum - balanced))
    assert best == 34 and orbits(optimum) == (584, 73, 38)
    full = set()
    for a, b in short:
        for u, x in pad(a):
            for v, y in pad(b):
                if fit(x, y):
                    full.add(normal(u, v))
    print("Full boards", orbits(full))
    assert orbits(full) == (359136, 44892, 22490)
    assert normal(fullred, fullyellow) in full
    assert normal(red, yellow) in optimum
    print(
        "Full boards by shared squares, modulo board symmetries",
        sorted(
            Counter(
                sum(a != "." and b != "." for a, b in zip(s, t)) for s, t in full
            ).items()
        ),
    )


# Each string is a board in row order. A dot means empty.
reps = [
    "....PPP...S....SH...P...HS..P.SH...P....PPP..H.P.",
    "....PPP..S....PS....P...SHH.P..HH.PP....PP..S....",
    "....PPP..SP...PS....P...SHH.P..HH..P....PP..S....",
    "....PPP.P..P.PH..HS...HSH...P....S....S...PP....P",
    "....PPP.P..P.PH..S....HHH.S.P.S........S..PP....P",
    "....PPP.P..P.PH..S...H.HH.S..PS........S..PP....P",
    "....PPP.P..P.PH..S...HH.HPS...S........S..PP....P",
    "....PPP.P..P.PH..S...HHH..S...S.P......S..PP....P",
    "....PPP.P.H..P...HS...HSH...P....S.P..S...PP....P",
    "....PPP.P.H..P...S..PSH.H.P...S........SP..P.H.P.",
    "....PPP.P.H..PH...S...HSH...P..P.S....S...PP....P",
    "....PPP.P.H..PH...S..HHS.......PPS....S...PP....P",
    "....PPP.P.H..PH...S..HHSP.......PS....S...PP....P",
    "....PPP.P.H..PH..HS....SH...PP...S....S...PP....P",
    "....PPP.P.H..PH..HS...HS....P...PS....S...PP....P",
    "....PPP.P.H..PH..HS..H.S.....P..PS....S...PP....P",
    "....PPP.P.H..PH..S.....HH.S.PPS........S..PP....P",
    "....PPP.P.H..PH..S....H.HPS.P.S........S..PP....P",
    "....PPP.P.H..PH..S....HH..S.P.S.P......S..PP....P",
    "....PPP.P.H..PH..S...H..HPS..PS........S..PP....P",
    "....PPP.P.H..PH..S...HH..PS...S.P......S..PP....P",
    "....PPP.P.H..PH..S...HH.P.S...S.P......S..PP....P",
    "....PPP.P.H..PH..S...HP.H.S..PS........S..PP....P",
    "....PPP.P.H..PH..S...PH.H.S.P.S........S..PP....P",
    "....PPP.S....P...S..PS..HH....S...P...HPP..P.H.P.",
    "....PPPHP.H..P...S...PH.H.S...S....P...S..PP....P",
    "....PPPP....PP...SH..HS..HH...P.S....S....P....PP",
    "....PPPP....PP..S.H..H...SH..S.P.H....S...P....PP",
    "....PPPP....PP..SH...H..HS...S....P...S...P....PP",
    "....PPPP....PP..SH..PH..HS...S....P...S...P..H.P.",
    "....PPPP..H.P...S....H...S.H.S.P..P...S..PP..H.P.",
    "....PPPP..H.P...S....H..PS.H.S....P...S..PP..H.P.",
    "....PPPP..H.P...S...HH...S...S.P..P...S...P....PP",
    "....PPPP..H.P...S...HH..PS...S....P...S...P....PP",
    "....PPPP..H.P...S.H..H...S...S.P.H....S..PP....PP",
    "....PPPP..H.P...SH.......S.HPS....P...S..PP..H.P.",
    "....PPPP..H.P...SH....H..S..PP....S.P.S...P..H.P.",
    "....PPPP..H.P...SH...H...S...S....P...S..PP....PP",
    "....PPPP..H.P...SH...H...S.H.S....P...S..PP.P..P.",
    "....PPPP..H.P...SH..H....S..PS....P...S...P....PP",
    "....PPPP..H.P...SH..HH...S...S....P...S...P....PP",
    "....PPPP..H.P...SH..PH...S...S....P...S..PP..H.P.",
    "....PPPP..H.P...SHH..H...S...SP.......S..PP....PP",
    "....PPPP..H.P..HSH.......S..PP....S...S...PP.H.P.",
    "....PPPP..H.PP..S.H..H...S...S.P.H....S...P....PP",
    "....PPPP..H.PP..SH...H...S...S....P...S...P....PP",
    "....PPPP..H.PP..SH..PH...S...S....P...S...P..H.P.",
    "....PPPP..H.PP..SHH..H...S...SP.......S...P....PP",
    "....PPPP.H..PP...SH..HSP..H.....S....S....P....PP",
    "....PPPP.HH.P....S..HHSP........S.P..S....P....PP",
    "....PPPP.HH.P....SH..HSP........S....S...PP....PP",
    "....PPPP.HH.PP...SH..HSP........S....S....P....PP",
    "....PPPP.P..P...SH..HH..HS...S....P...S...P....PP",
    "....PPPPP....P....S..HHS....H..PPS....S....P.H..P",
    "....PPPPP....P....S..HHSH....H.P.S....S...PP....P",
    "....PPPPP....P...HS...HSH...P....S....S...PP....P",
    "....PPPPP....P...HS..H.SH....P.H.S....S...PP....P",
    "....PPPPP....P...HS..HHSH.......PS....S...PP....P",
    "....PPPPP....P...S....HHH.S.P.S........S..PP....P",
    "....PPPPP....P...S...H..HPS.HPS........S...P.H..P",
    "....PPPPP....P...S...H.HH.S..PS........S..PP....P",
    "....PPPPP....P...S...H.HH.S..PS....P...S...P.H..P",
    "....PPPPP....P...S...H.HH.S.HPS........S...P..P.P",
    "....PPPPP....P...S...HH..PS.H.S.P......S...P.H..P",
    "....PPPPP....P...S...HH.HPS...S........S..PP....P",
    "....PPPPP....P...S...HH.HPS...S....P...S...P.H..P",
    "....PPPPP....P...S...HH.HPS.H.S........S...P..P.P",
    "....PPPPP....P...S...HH.P.S.H.S.P......S...P.H..P",
    "....PPPPP....P...S...HHH..S...S.P......S..PP....P",
    "....PPPPP....P...S...HHH..S...S.P..P...S...P.H..P",
    "....PPPPP....P...S...HHH..S.H.S.P......S...P..P.P",
    "....PPPPP....P...S...HHHH.S...S........S..PP....P",
    "....PPPPP....P...S...HHHH.S...S....P...S...P..P.P",
    "....PPPPP....P...S...HP.H.S.HPS........S...P.H..P",
    "....PPPPP....P...S...PH.H.S.P.S....H...S...P.H..P",
    "....PPPPP....P.P.H..PHH.HS....S...PP....S....S...",
    "....PPPPP....PP..HS...HSH...P....S....S....P.H..P",
    "....PPPPP....PP..S....HHH.S.P.S........S...P.H..P",
    "....PPPPP....PP..S...H.HH.S..PS........S...P.H..P",
    "....PPPPP....PP..S...HH.HPS...S........S...P.H..P",
    "....PPPPP....PP..S...HHH..S...S.P......S...P.H..P",
    "....PPPPP....PP..S...HHHH.S...S........S...P..P.P",
    "....PPPPP.H..P...HS..HHS........PS....S...PP....P",
    "....PPPPP.P.H..S....PH..HSH...S....P....PP...S...",
    "....PS...S.....S....PH..SH..P..HH.PP....PP..P.PP.",
    "....S....S....P....S...HSH.HPP....PPP..P.P.PPH...",
    "....S....S....PH...S...HS..HPP....PP.H.P.P.PP.P..",
    "....S...P..P.P..HH..P.HHS...S....PP....PS..PP.P..",
    "....S...P..PPP...HPP..HSH...S....PP...S....P.H..P",
    "....S...S....P..HH..P..HS...S....PP...HPP..PP.PP.",
    "....S...S....P..HH..P..HS...S....PP..P.PP..P.HPP.",
    "....S...S....P..HH..P..HS.H.S....PP..P.PP..P..P.P",
    "....S...S....P..HH..P..HS.H.S....PP..P.PP..PP.P..",
    "....S...S....P..HH..PH.HS...P....PPP...PS..PP.P..",
    "....S...S....PH.HH..P..HS...P....PP....PS.PPP.P..",
    "....S...S...PPH..HPP...SH...P...HPP...S...PP....P",
    "....S..P....PP..HH.P..SHS...P....PP....S..P.P.H.P",
    "....S..P....PP..HH.PP.SHS...P....PP....S..P.P.H..",
    "....S..P....PP..SH....H.HSH.PP....P.P.S...P....PP",
    "....S..P....PP.HSH......HSH.PP....P...S...PP...PP",
    "....S..PP....P...HS...HSH.H.P....PP...S.P.PP....P",
    "....S..PP....P...HSH..HSH...P....PP...S...PP...PP",
    "....S..PP....P..HH..P.HHS...P....SP....S..PPP.P..",
    "....S..PP....P..HH..P.HHS...S....PP....PS..PP.P..",
    "....S..PP....PP.HH..P..HS...PP...SP....S...PPH...",
    "....S..PP....PP.HH..P.HHS...P....SP....S...PP.P..",
    "....S..PP...PP...S....S.HHH.P.P.H.P..S....P....PP",
    "....SP...S.....S....PH..SH..P..HH.PP....PP..P.PP.",
    "...HPP...S....PH...S....S..HPP....PP...S.P.PPH...",
    "...HPP...S....PH...SH...S...PP....PP...S...PPH..P",
    "...HPP...S....PS....P...SH..P..HH.PP....PP..S..P.",
    "...HPP..S....P...S..PS..HH....S...P....PPP.P.H.P.",
    "...HPP..S....P...S..PS..HH....S...P..P.PP..P.H.P.",
    "...HPP.P....PP...S...HS....P..P.S.P..S...HP..H.P.",
    "...HPP.P....PP...S...HS..HH...P.S.P..S....P....PP",
    "...HPP.P....PP...S...HS.HH....P.S.P..S....P....PP",
    "...HPP.P....PP..S....H..HS...S.P..P...S...P....PP",
    "...HPP.P....PP..S...PH..HS...S.P..P...S...P..H.P.",
    "...HPP.P....PP..SH......HS..PS....P...S...P....PP",
    "...HPP.P....PP..SH...H..HS...S....P...S...P....PP",
    "...HPP.P....PP..SH..P...HS..PS....P...S...P..H.P.",
    "...HPP.P....PP..SH..PH..HS...S....P...S...P.P..P.",
    "...HPP.P..H.P....S..HHS....P..P.S.P..S....P....PP",
    "...HPP.P..H.P....S..HHSP......P.S.P..S....P....PP",
    "...HPP.P..H.P...S...H...HS..PS.P..P...S...P....PP",
    "...HPP.P..H.P...S...HH...S...SPP..P...S...P....PP",
    "...HPP.P..H.P...S...HH..PS...SP...P...S...P....PP",
    "...HPP.P..H.P...SH..H....S..PSP...P...S...P....PP",
    "...HPP.P..H.PP..SH...H...S...SP...P...S...P....PP",
    "...HPP.P..P.PP..S....H..HS...S....P...S...P....PP",
    "...HPP.P..P.PP..S...PH..HS...S....P...S...P..H.P.",
    "...HPP.P.H..PP...S...HSPH.......S.P..S....P....PP",
    "...HPP.P.P..P...S...HH..HS...S.P..P...S...P....PP",
    "...HPP.P.P..P...SH..H...HS..PS....P...S...P....PP",
    "...HPP.P.PP.P...S...HH..HS...S....P...S...P....PP",
    "...HPP.P.S...PP....PPH..S....S...HP....S..P.P.H..",
    "...HPP.PP....P....S...HSH..HP..P.S....S...PP....P",
    "...HPP.PP....P....S..HHS...H...PPS....S...PP....P",
    "...HPP.PP....P...HS....SH..HPP...S....S...PP....P",
    "...HPP.PP....P...HS...HSH...P....SP...S...PP....P",
    "...HPP.PP....P...S.....HH.SHPPS........S..PP....P",
    "...HPP.PP....P...S....H.HPSHP.S........S..PP....P",
    "...HPP.PP....P...S....HH..SHP.S.P......S..PP....P",
    "...HPP.PP....P...S....HHH.S.P.S...P....S..PP....P",
    "...HPP.PP....P...S...H..HPSH.PS........S..PP....P",
    "...HPP.PP....P...S...H.HH.S..PS...P....S..PP....P",
    "...HPP.PP....P...S...HH..PSH..S.P......S..PP....P",
    "...HPP.PP....P...S...HH.HPS...S...P....S..PP....P",
    "...HPP.PP....P...S...HH.P.SH..S.P......S..PP....P",
    "...HPP.PP....P...S...HHH..S...S.P.P....S..PP....P",
    "...HPP.PP....P...S...HP.H.SH.PS........S..PP....P",
    "...HPP.PP....P...S...PH.H.SHP.S........S..PP....P",
    "...HPP.PP....P.P.H..PH..HS...PS...PP....S....S...",
    "...HPP.PP.P..P....S...HSH..HP....S....S...PP....P",
    "...PPPP.P.H..PH...S...HSH...P....S....S...PP....P",
    "...PPPP.P.H..PH...S..HHS........PS....S...PP....P",
    "...PPPPP..H.P...S....H...S.H.S....P...S..PP..H.P.",
    "...PPPPP..H.P...S...HH...S...S....P...S...P....PP",
    "...PPPPPP....P....S..HHS....H...PS....S....P.H..P",
    "...S....S....PP...S....SH..HP..H.P.P....PP.PPH.P.",
    "...S....S....PP...S....SH.HHP..H.P.P....PP.PP.P..",
    "...S....S....PP...S.P..SH..HP..H.P.P....PP.P.H.P.",
    "...S...P....PP..SH....H.HSH.PP....P.P.S...P....PP",
    "...S...P....PP.HSH......HSH.PP....P...S...PP...PP",
    "..H.P.P..S....PH...SH...S...PP....PP...S...PPH..P",
    "..H.P.P.P..P.PH...S...HSH...P..P.S....S...PP....P",
    "..H.P.P.P..P.PH...S..HHS.......PPS....S...PP....P",
    "..H.P.P.P..P.PH..HS....SH...PP...S....S...PP....P",
    "..H.P.P.P..P.PH..S....H.HPS.P.S........S..PP....P",
    "..H.P.P.P..P.PH..S....HH..S.P.S.P......S..PP....P",
    "..H.P.P.P..P.PH..S...H..HPS..PS........S..PP....P",
    "..H.P.P.P..P.PH..S...HH..PS...S.P......S..PP....P",
    "..H.P.P.P..P.PH..S...HH.P.S...S.P......S..PP....P",
    "..H.P.P.P..P.PH..S...HP.H.S..PS........S..PP....P",
    "..H.P.P.P..P.PH..S...PH.H.S.P.S........S..PP....P",
    "..H.P.P.P.H..PH...S...HS....P..PPS....S...PP....P",
    "..H.P.P.P.H..PH...S...HSP...P...PS....S...PP....P",
    "..H.P.P.P.H..PH...S..H.S.....P.PPS....S...PP....P",
    "..H.P.P.P.H..PH...S..H.SP....P..PS....S...PP....P",
    "..H.P.P.P.H..PH..S....P.H.S.PPS........S..PP....P",
    "..H.P.P.P.H..PH..S...H...PS..PS.P......S..PP....P",
    "..H.P.P.P.H..PH..S...P..H.S.PPS........S..PP....P",
    "..H.P.P.P.H..PH..S...PH...S.P.S.P......S..PP....P",
    "..H.P.PHP..P.P...S...PH.H.S...S....P...S..PP....P",
    "..H.P.PHP.H..P...S...P..H.S..PS....P...S..PP....P",
    "..H.P.PHP.H..P...S...PH...S...S.P..P...S..PP....P",
    "..H.P.PP....PP...S...HS..HH...P.S.P..S....P....PP",
    "..H.P.PP....PP...SH...S..HH.P.P.S....S....P....PP",
    "..H.P.PP....PP...SH..HS...HP..P.S....S....P....PP",
    "..H.P.PP....PP...SH..HS.P.H...P.S....S....P....PP",
    "..H.P.PP....PP...SH..HSP..H...P.S....S....P....PP",
    "..H.P.PP....PP..S....H...SH..S.P..P...S...P....PP",
    "..H.P.PP....PP..S...PH...SH..S.P..P...S...P..H.P.",
    "..H.P.PP....PP..S.H......SH.PS.P.H....S...P....PP",
    "..H.P.PP....PP..S.H..H...SH..SPP......S...P....PP",
    "..H.P.PP....PP..SH......HSH.PS....P...S...P....PP",
    "..H.P.PP....PP..SH...H..HS...S...PP...S...P....PP",
    "..H.P.PP..H.P...S....H...SH..S.P..P...S..PP....PP",
    "..H.P.PP..H.P...S....H..PSH..S....P...S..PP....PP",
    "..H.P.PP..H.P...S...H....SH.PS.P..P...S...P....PP",
    "..H.P.PP..H.P...S...H...PSH.PS....P...S...P....PP",
    "..H.P.PP..H.P...S...HH...S...S.P.PP...S...P....PP",
    "..H.P.PP..H.P...S...HH..PS...S...PP...S...P....PP",
    "..H.P.PP..H.P...SH.......SH.PS....P...S..PP....PP",
    "..H.P.PP..H.P...SH...H...S...S...PP...S..PP....PP",
    "..H.P.PP..H.P...SH..H....S..PS...PP...S...P....PP",
    "..H.P.PP..H.PP..S....H..PSH..S....P...S...P....PP",
    "..H.P.PP..H.PP..SH.......SH.PS....P...S...P....PP",
    "..H.P.PP..H.PP..SH...H...S...S...PP...S...P....PP",
    "..H.P.PP..P.PP...S...HS..HH...P.S....S....P....PP",
    "..H.P.PP..P.PP..S....H...SH..S.P.H....S...P....PP",
    "..H.P.PP..P.PP..S....H..HSH..S....P...S...P....PP",
    "..H.P.PP..P.PP..S....H..HSH..SP.......S...P....PP",
    "..H.P.PP.H..PP...S...HSP..H.....S.P..S....P....PP",
    "..H.P.PP.H..PP...SH...SP..H.P...S....S....P....PP",
    "..H.P.PP.HP.PP...S...HSP..H.....S....S....P....PP",
    "..H.P.PP.P..P...S...HH...SH..S.P..P...S...P....PP",
    "..H.P.PPP....P....S...HSH...P..P.S....S...PP....P",
    "..H.P.PPP....P....S..H.S....HP.PPS....S....P.H..P",
    "..H.P.PPP....P....S..HHS.......PPS....S...PP....P",
    "..H.P.PPP....P....S..HHS.......PPS.P..S....P.H..P",
    "..H.P.PPP....P....S..HHS....H..PPS....S....P..P.P",
    "..H.P.PPP....P...HS....SH...PP...S....S...PP....P",
    "..H.P.PPP....P...HS...HSH...P....S....S...PP....P",
    "..H.P.PPP....P...HS..H.SH....P..PS....S...PP....P",
    "..H.P.PPP....P...S.....HH.S.PPS........S..PP....P",
    "..H.P.PPP....P...S....H.HPS.P.S........S..PP....P",
    "..H.P.PPP....P...S....HH..S.P.S.P......S..PP....P",
    "..H.P.PPP....P...S....HHH.S.P.S........S..PP....P",
    "..H.P.PPP....P...S...H...PS.HPS.P......S...P.H..P",
    "..H.P.PPP....P...S...H..HPS..PS........S..PP....P",
    "..H.P.PPP....P...S...H..HPS..PS....P...S...P.H..P",
    "..H.P.PPP....P...S...H..HPS.HPS........S...P..P.P",
    "..H.P.PPP....P...S...H.HH.S..PS........S..PP....P",
    "..H.P.PPP....P...S...H.HH.S..PS....P...S...P..P.P",
    "..H.P.PPP....P...S...HH..PS...S.P......S..PP....P",
    "..H.P.PPP....P...S...HH..PS...S.P..P...S...P.H..P",
    "..H.P.PPP....P...S...HH..PS.H.S.P......S...P..P.P",
    "..H.P.PPP....P...S...HH.HPS...S........S..PP....P",
    "..H.P.PPP....P...S...HH.HPS...S....P...S...P..P.P",
    "..H.P.PPP....P...S...HH.P.S...S.P......S..PP....P",
    "..H.P.PPP....P...S...HH.P.S...S.P..P...S...P.H..P",
    "..H.P.PPP....P...S...HH.P.S.H.S.P......S...P..P.P",
    "..H.P.PPP....P...S...HHH..S...S.P......S..PP....P",
    "..H.P.PPP....P...S...HHH..S...S.P..P...S...P..P.P",
    "..H.P.PPP....P...S...HP.H.S..PS........S..PP....P",
    "..H.P.PPP....P...S...HP.H.S..PS....P...S...P.H..P",
    "..H.P.PPP....P...S...HP.H.S.HPS........S...P..P.P",
    "..H.P.PPP....P...S...P..H.S.PPS....H...S...P.H..P",
    "..H.P.PPP....P...S...PH...S.P.S.P..H...S...P.H..P",
    "..H.P.PPP....P...S...PH.H.S.P.S........S..PP....P",
    "..H.P.PPP....P...S...PH.H.S.P.S....H...S...P..P.P",
    "..H.P.PPP....PP...S...HSH...P..P.S....S....P.H..P",
    "..H.P.PPP....PP..HS....SH...PP...S....S....P.H..P",
    "..H.P.PPP....PP..HS...HSH...P....S....S....P..P.P",
    "..H.P.PPP....PP..S.....HH.S.PPS........S...P.H..P",
    "..H.P.PPP....PP..S....H.HPS.P.S........S...P.H..P",
    "..H.P.PPP....PP..S....HH..S.P.S.P......S...P.H..P",
    "..H.P.PPP....PP..S....HHH.S.P.S........S...P..P.P",
    "..H.P.PPP....PP..S...PH.H.S.P.S........S...P.H..P",
    "..H.P.PPP.H..P....S..HHSP.......PS....S...PP....P",
    "..H.P.PPP.H..P...HS...HS....P...PS....S...PP....P",
    "..H.P.PPP.H..P...HS..H.S.....P..PS....S...PP....P",
    "..H.P.PPP.P..P....S...HSH...P....S....S...PP....P",
    "..H.P.PPP.P..P....S..H.SH....P.H.S....S...PP....P",
    "..H.P.PPP.P..P....S..HHSH.......PS....S...PP....P",
    "..H.P.PPP.P..PP...S...HSH...P....S....S....P.H..P",
    "..HH..P.P..P.PH..S...PH...S.P.S.P......S..PP....P",
    "..HH..P.P.H..PH..S...P....S.PPS.P......S..PP....P",
    "..HH..PP....PP...S....S..HH.P.P.S.P..S....P....PP",
    "..HH..PP....PP...S...HS...HP..P.S.P..S....P....PP",
    "..HH..PP....PP...S...HS.P.H...P.S.P..S....P....PP",
    "..HH..PP....PP...S...HSP..H...P.S.P..S....P....PP",
    "..HH..PP....PP...SH...S...HPP.P.S....S....P....PP",
    "..HH..PP....PP...SH...S.P.H.P.P.S....S....P....PP",
    "..HH..PP....PP...SH...SP..H.P.P.S....S....P....PP",
    "..HH..PP....PP..S........SH.PS.P..P...S...P....PP",
    "..HH..PP....PP..S....H...S...S.P.PP...S...P....PP",
    "..HH..PP....PP..S....H...SH..S.P..P...S...P....PP",
    "..HH..PP....PP..S...P....SH.PS.P..P...S...P..H.P.",
    "..HH..PP....PP..S...PH...S...S.P.PP...S...P..H.P.",
    "..HH..PP....PP..S...PH...SH..S.P..P...S...P.P..P.",
    "..HH..PP....PP..S.H......SH.PSPP......S...P....PP",
    "..HH..PP....PP..SH......HS..PS...PP...S...P....PP",
    "..HH..PP..H.P...S........SH.PS.P..P...S..PP....PP",
    "..HH..PP..H.P...S.......PSH.PS....P...S..PP....PP",
    "..HH..PP..H.P...S....H...S...S.P.PP...S..PP....PP",
    "..HH..PP..H.P...S....H..PS...S...PP...S..PP....PP",
    "..HH..PP..H.P...S...H....S..PS.P.PP...S...P....PP",
    "..HH..PP..H.P...S...H...PS..PS...PP...S...P....PP",
    "..HH..PP..H.P...SH.......S..PS...PP...S..PP....PP",
    "..HH..PP..H.PP..S.......PSH.PS....P...S...P....PP",
    "..HH..PP..H.PP..S....H..PS...S...PP...S...P....PP",
    "..HH..PP..H.PP..SH.......S..PS...PP...S...P....PP",
    "..HH..PP..P.PP...S....S..HH.P.P.S....S....P....PP",
    "..HH..PP..P.PP...S...HS...HP..P.S....S....P....PP",
    "..HH..PP..P.PP...S...HS.P.H...P.S....S....P....PP",
    "..HH..PP..P.PP...S...HSP..H...P.S....S....P....PP",
    "..HH..PP..P.PP..S........SH.PS.P.H....S...P....PP",
    "..HH..PP..P.PP..S.......HSH.PS....P...S...P....PP",
    "..HH..PP..P.PP..S.......HSH.PSP.......S...P....PP",
    "..HH..PP..P.PP..S....H...SH..SPP......S...P....PP",
    "..HH..PP..P.PP..S....H..HS...S...PP...S...P....PP",
    "..HH..PP.H..PP...S....SP..H.P...S.P..S....P....PP",
    "..HH..PP.H..PP...S...HSP........SPP..S....P....PP",
    "..HH..PP.HP.PP...S....SP..H.P...S....S....P....PP",
    "..HH..PP.P..P...S....H...SH..S.P..P...S..PP....PP",
    "..HH..PP.P..P...S...H....SH.PS.P..P...S...P....PP",
    "..HH..PP.P..P...S...HH...S...S.P.PP...S...P....PP",
    "..HH..PPP....P....S....SH...PP.P.S....S...PP....P",
    "..HH..PPP....P....S...HS....P..PPS....S...PP....P",
    "..HH..PPP....P....S...HSH...P..P.S....S...PP....P",
    "..HH..PPP....P...HS....SH...PP...S....S...PP....P",
    "..HH..PPP....P...S.....HH.S.PPS.P......S..PP....P",
    "..HH..PPP....P...S....H..PS.P.S.P......S..PP....P",
    "..HH..PPP....P...S....H.P.S.P.S.P......S..PP....P",
    "..HH..PPP....P...S....HH..S.P.S.P......S..PP....P",
    "..HH..PPP....P...S...P....S.PPS.P..H...S...P.H..P",
    "..HH..PPP....P...S...PH...S.P.S.P......S..PP....P",
    "..HH..PPP....P...S...PH...S.P.S.P..H...S...P..P.P",
    "..HH..PPP....PP...S....SH...PP.P.S....S....P.H..P",
    "..HH..PPP....PP...S...HS....P..PPS....S....P.H..P",
    "..HH..PPP....PP...S...HSH...P..P.S....S....P..P.P",
    "..HH..PPP....PP..HS....SH...PP...S....S....P..P.P",
    "..HH..PPP....PP..S....H..PS.P.S.P......S...P.H..P",
    "..HH..PPP....PP..S....H.P.S.P.S.P......S...P.H..P",
    "..HH..PPP....PP..S....HH..S.P.S.P......S...P..P.P",
    "..HH..PPP....PP..S...PH...S.P.S.P......S...P.H..P",
    "..HH..PPP..H.P...S......HPS.PPS........S..PP....P",
    "..HH..PPP.H..P....S...HSP...P...PS....S...PP....P",
    "..HH..PPP.H..P...HS....S....PP..PS....S...PP....P",
    "..HH..PPP.P..P....S....SH...PP...S....S...PP....P",
    "..HH..PPP.P..P....S...HSH...P....S....S...PP....P",
    "..HH..PPP.P..P....S..HHS.......PPS....S...PP....P",
    "..HH..PPP.P..P...S...HH..PS...S.P......S..PP....P",
    "..HH..PPP.P..P...S...HH.P.S...S.P......S..PP....P",
    "..HH..PPP.P..PP...S....SH...PP...S....S....P.H..P",
    "..HH..PPP.P..PP...S...HSH...P....S....S....P..P.P",
    "..HH.P.P....PP...S....S....PP.P.S.P..S...HP..H.P.",
    "..HH.P.P....PP...S....S..HH.P.P.S.P..S....P....PP",
    "..HH.P.P....PP...S....S.HH..P.P.S.P..S....P....PP",
    "..HH.P.P....PP...S...HS....P..P.S.P..S....P....PP",
    "..HH.P.P....PP...S...HS....P..P.S.P..S...HP.P..P.",
    "..HH.P.P....PP...S...HS.H.P...P.S.P..S....P....PP",
    "..HH.P.P....PP...S...HS.P.H...P.S.P..S....P....PP",
    "..HH.P.P....PP...S...HSP......P.S.P..S....P....PP",
    "..HH.P.P....PP...S..PHS....P..P.S.P..S....P..H.P.",
    "..HH.P.P....PP...S..PHSP......P.S.P..S....P..H.P.",
    "..HH.P.P....PP..S.......HS..PS.P..P...S...P....PP",
    "..HH.P.P....PP..S....H...S...SPP..P...S...P....PP",
    "..HH.P.P....PP..S....H..HS...S.P..P...S...P....PP",
    "..HH.P.P....PP..S...P...HS..PS.P..P...S...P..H.P.",
    "..HH.P.P....PP..S...PH...S...SPP..P...S...P..H.P.",
    "..HH.P.P....PP..S...PH..HS...S.P..P...S...P.P..P.",
    "..HH.P.P....PP..SH......HS..PP....P.S.S...P....PP",
    "..HH.P.P....PP..SH......HS..PS....P...S...P....PP",
    "..HH.P.P....PP..SH....S.HS..PP....P...S...P....PP",
    "..HH.P.P....PP..SH..P...HS..PS....P...S...P.P..P.",
    "..HH.P.P....PP.SSH......HS..PP....P...S...P....PP",
    "..HH.P.P..H.P....S..H.S....PP.P.S.P..S....P....PP",
    "..HH.P.P..H.PP..S....H..PS...SP...P...S...P....PP",
    "..HH.P.P..H.PP..SH.......S..PSP...P...S...P....PP",
    "..HH.P.P..P.PP..S.......HS..PS....P...S...P....PP",
    "..HH.P.P..P.PP..S....H..HS...S....P...S...P....PP",
    "..HH.P.P..P.PP..S...P...HS..PS....P...S...P..H.P.",
    "..HH.P.P..P.PP..S...PH..HS...S....P...S...P.P..P.",
    "..HH.P.P.H..PP...S....SPH...P...S.P..S....P....PP",
    "..HH.P.P.P..P....S..HHS....P..P.S.P..S....P....PP",
    "..HH.P.PP....P....S....SH..HPP.P.S....S...PP....P",
    "..HH.P.PP....P....S...HS...HP..PPS....S...PP....P",
    "..HH.P.PP....P....S...HSH...P..P.SP...S...PP....P",
    "..HH.P.PP....P...HS....SH...PP...SP...S...PP....P",
    "..HH.P.PP....P...S....H..PSHP.S.P......S..PP....P",
    "..HH.P.PP....P...S....H.P.SHP.S.P......S..PP....P",
    "..HH.P.PP....P...S....HH..S.P.S.P.P....S..PP....P",
    "..HH.P.PP....P...S...PH...SHP.S.P......S..PP....P",
    "..HH.P.PP.P..P....S....SH..HPP...S....S...PP....P",
    "..HH.P.PP.P..P....S...HSH...P....SP...S...PP....P",
    "..HH.PPP....PP..S....H...S...S.P..P...S...P....PP",
    "..HH.PPP....PP..S...PH...S...S.P..P...S...P..H.P.",
    "..HH.PPP..H.P...S....H...S...S.P..P...S..PP....PP",
    "..HH.PPP..H.P...S....H..PS...S....P...S..PP....PP",
    "..HH.PPP..H.P...S...H....S..PS.P..P...S...P....PP",
    "..HH.PPP..H.P...S...H...PS..PS....P...S...P....PP",
    "..HH.PPP..H.P...SH.......S..PS....P...S..PP....PP",
    "..HH.PPP..H.PP..S....H..PS...S....P...S...P....PP",
    "..HH.PPP..H.PP..SH.......S..PS....P...S...P....PP",
    "..HH.PPP.H..PP...S...HSP........S.P..S....P....PP",
    "..HH.PPP.P..P...S...HH...S...S.P..P...S...P....PP",
    "..HHH..P....PP...S....S...HPP.P.S.P..S....P....PP",
    "..HHH..P....PP...S....S.P.H.P.P.S.P..S....P....PP",
    "..HHH..P....PP...S....SP..H.P.P.S.P..S....P....PP",
    "..HHH..P....PP...S...HS....P..P.SPP..S....P....PP",
    "..HHH..P....PP...S...HSP......P.SPP..S....P....PP",
    "..HHH..P....PP..S........SH.PSPP..P...S...P....PP",
    "..HHH..P....PP..S.......HS..PS.P.PP...S...P....PP",
    "..HHH..P....PP..S....H...S...SPP.PP...S...P....PP",
    "..HHH..P..P.PP..S.......HS..PS...PP...S...P....PP",
    "..HPP.PP....PP..S....H...SH..S....P...S...P....PP",
    "..HPP.PP....PP..S...PH...SH..S....P...S...P..H.P.",
    "..HPP.PP....PP..S.H..H...SH..SP.......S...P....PP",
    "..HPP.PP..H.P...S....H...SH..S....P...S..PP....PP",
    "..HPP.PP..H.P...S...H....SH.PS....P...S...P....PP",
    "..HPP.PP..H.P...S...HH...S...S...PP...S...P....PP",
    "..HPP.PP.P..P...S...HH...SH..S....P...S...P....PP",
    "..HPP.PPP....P....S...HSH...P....S....S...PP....P",
    "..HPP.PPP....P....S..H.SH....P.H.S....S...PP....P",
    "..HPP.PPP....P....S..HHS........PS....S...PP....P",
    "..HPP.PPP....P....S..HHS........PS.P..S....P.H..P",
    "..HPP.PPP....PP...S...HSH...P....S....S....P.H..P",
    "..HPPH.P....PP..S.......HSH.PS....P...S...P....PP",
    "..HPPH.P....PP..S....H...SH..SP...P...S...P....PP",
    "..HPPH.P....PP..S....H..HS...S...PP...S...P....PP",
    "..HPPH.PP....P....S....SH..HPP...S....S...PP....P",
    "..HPPH.PP....P....S...HS...HP...PS....S...PP....P",
    "..HPPH.PP....P....S...HSH...P....SP...S...PP....P",
    "..HPPH.PP....P....S..H.S...H.P..PS....S...PP....P",
    "..HPPH.PP....P....S..HHS........PSP...S...PP....P",
    "..P.PP.P....PP...S....S.HH.HP...S....S....P....PP",
    "..P.PP.P....PP...S....S.HH.HP...S....S...PP..H.P.",
    "..P.PP.P....PP...S...HS..HHH..P.S....S....P....PP",
    "..P.PP.P....PP...S...HS.H..P....S.P..S...HP..H.P.",
    "..P.PP.P....PP...S...HS.H.PH....S....S....P....PP",
    "..P.PP.P....PP...S...HS.H.PH....S....S...PP..H.P.",
    "..P.PP.P....PP...S...HS.HH......S.P..S....P....PP",
    "..P.PP.P....PP...S...HS.HH.H....S....S....P....PP",
    "..P.PP.P....PP...S...HS.HH.H....S....S...PP.P..P.",
    "..P.PP.P....PP...S...HSPH..H....S....S....P....PP",
    "..P.PP.P....PP...S...HSPH..H....S....S...PP..H.P.",
    "..P.PP.P....PP...S..PHS.HH......S.P..S....P..H.P.",
    "..P.PP.P....PP..S....H..HS.H.S.P.H....S...P....PP",
    "..P.PP.P....PP..SH...H..HS...S....P...S...P....PP",
    "..P.PP.P....PP..SH...H..HS.H.SP.......S...P....PP",
    "..P.PP.P..H.PH...S...HS.H..P....S....S...PP....PP",
    "..P.PP.P..H.PP..SH...H...S.H.SP.......S...P....PP",
    "..P.PP.PP....P...HS...HSH..HP....S....S...PP....P",
    "..P.PP.PP....P...S....HHH.SHP.S........S..PP....P",
    "..P.PP.PP....P...S...H.HH.SH.PS........S..PP....P",
    "..P.PP.PP....P...S...HH.HPSH..S........S..PP....P",
    "..P.PP.PP....P...S...HHH..SH..S.P......S..PP....P",
    "..P.PP.PP....P...S...HHHH.S...S...P....S..PP....P",
    "..P.PPPP....PP...S...HS....P....S....S...HP..H.P.",
    "..P.PPPP....PP...S...HS..HH.....S....S....P....PP",
    "..P.PPPP....PP...S...HS.HH......S....S....P....PP",
    "..P.PPPP....PP...S...HSP........S.H..S...HP..H.P.",
    "..P.PPPP..H.P....S...HS..HH.....S....S...PP....PP",
    "..P.PPPP..H.P....S...HS.HH......S....S...PP....PP",
    "..P.PPPP..H.P....S...HSP...H....S....S...PP..H.P.",
    "..P.PPPP..H.P....S...HSP...H....S.H..S....P....PP",
    "..P.PPPP..H.P....S..HHSP...H....S....S....P....PP",
    "..S...PP....PP...S....SH.HH.P...S...PPH...P....PP",
    "..S...PP....PP...S....SH.HH.P...S..P.P.H..P....PP",
    "..S...PP....PP...S...HS..HH.....S...PPH...P.P..PP",
    "..S...PP....PP...S...HS..HH.....S..P.P.H..P.P..PP",
    "..S...PP....PP...S...HSH.HH.....S....P.PP.P....PP",
    "..S...PP....PP...S...HSH.HH.....S....P.PP.PP....P",
    "..S...PP....PP...S...HSH.HH.....S...PP.P..P....PP",
    "..S...PP....PP...S...HSH.HH.....S..P.P..P.P....PP",
    "..S...PP....PP...S...HSH.HH.....S..PPP....P....PP",
    "..S...PP....PP..PS...HS..HH.....S...PPH...P....PP",
    "..S...PP....PP..PS...HS..HH.....S..P.P.H..P....PP",
    "..S...PPP....P...S....HHH.S.P.H.P.P....S..PP....P",
    ".H.P.PPP....PP..S....H...S...S....P...S...P....PP",
    ".H.P.PPP....PP..S....H...S.H.S....P...S..PP..H.P.",
    ".H.P.PPP....PP..S....H...S.P.S....P...S..HP..H.P.",
    ".H.P.PPP....PP..S.H..H...SH..SP.......S...P....PP",
    ".H.P.PPP..H.P...S........S.HPS....P...S..PP..H.P.",
    ".H.P.PPP..H.P...S....H...S...S....P...S..PP....PP",
    ".H.P.PPP..H.P...S....H...S.H.S....P...S..PP.P..P.",
    ".H.P.PPP..H.P...S...H....S..PS....P...S...P....PP",
    ".H.P.PPP..H.P...S...HH...S...S....P...S...P....PP",
    ".H.P.PPP..H.P...S...PH...S...S....P...S..PP..H.P.",
    ".H.P.PPP..H.P...S.H..H...S...SP.......S..PP....PP",
    ".H.P.PPP..H.PP..S.H..H...S...SP.......S...P....PP",
    ".H.P.PPP.P..P...S....H...S.H.S....P...S..PP..H.P.",
    ".H.P.PPP.P..P...S...HH...S...S....P...S...P....PP",
    ".H.P.PPPP....P....S...HSH...P....S....S...PP....P",
    ".H.P.PPPP....P..H.S..HHS........PS....S...PP....P",
    ".HH..PPP....PP..S....H...S...S.P..P...S...P....PP",
    ".HH..PPP....PP..SH......HS..PS....P...S...P....PP",
    ".HH..PPP..H.P...S....H...S...S.P..P...S..PP....PP",
    ".HH..PPP..H.P...S....H..PS...S....P...S..PP....PP",
    ".HH..PPP..H.P...S...H....S..PS.P..P...S...P....PP",
    ".HH..PPP..H.P...S...H...PS..PS....P...S...P....PP",
    ".HH..PPP..H.P...SH.......S..PS....P...S..PP....PP",
    ".HH..PPP..H.PP..S....H..PS...S....P...S...P....PP",
    ".HH..PPP..H.PP..SH.......S..PS....P...S...P....PP",
    ".HH..PPP..P.PP..S....H..HS...S....P...S...P....PP",
    ".HH..PPP.H..PP...S...HSP........S.P..S....P....PP",
    ".HH..PPP.P..P...S...HH...S...S.P..P...S...P....PP",
    ".HH..PPPP....P....S...HSH...P..P.S....S...PP....P",
    ".HH..PPPP....P...HS....SH...PP...S....S...PP....P",
    ".HH..PPPP....P...S....HH..S.P.S.P......S..PP....P",
    ".HH..PPPP.P..P....S...HSH...P....S....S...PP....P",
    ".HPP.P.P....PP...S....S.HH.HP...S....S....P....PP",
    ".HPP.P.P....PP...S...HS.H.PH....S....S....P....PP",
    ".HPP.P.P....PP...S...HS.HH......S.P..S....P....PP",
    ".HPP.P.P....PP...S...HSPH..H....S....S....P....PP",
    ".HPP.P.P....PP..S....H...S.H.SP.......S...P....PP",
    ".HPP.P.P....PP..S....H...S.H.SP.......S..PP..H.P.",
    ".HPP.P.P....PP..S....H..HS...S....P...S...P....PP",
    ".HPP.P.PP....P....S...HSH..HP....S....S...PP....P",
    ".HPP.PPP....PP...S...HS..HH.....S....S....P....PP",
    ".HPP.PPP....PP...S...HS.HH......S....S....P....PP",
    ".HPP.PPP....PP..S....H...S...S..HH....S...P....PP",
    ".HPP.PPP....PP..S....H...S...S.HH.....S...P....PP",
    ".HPPH.PP....PP...S....S..HH.P...S....S....P....PP",
    ".HPPH.PP....PP...S...HS...HP....S....S....P....PP",
    ".HPPH.PP....PP...S...HS.P.H.....S....S....P....PP",
    ".HPPH.PP....PP...S...HSP..H.....S....S....P....PP",
    ".HPPH.PP....PP..S....H...S...S.H.P....S...P....PP",
    ".HPPH.PP....PP..S....H...SH..S....P...S...P....PP",
    ".HPPH.PP....PP..S....H...SH..SP.......S...P....PP",
    ".HPPH.PPP....P....S...HSH...P....S....S...PP....P",
    ".P..P.PP....PP...S...H.S..S...H.S...P.HH..PP....P",
    ".P..P.PP....PP...SH..H.S..H.....SH..P.S...PP....P",
    ".P..P.PP....PP...SH..HS..HH...P.S....S....P....PP",
    ".P..P.PP....PP..HS...H.HH.S...S.....P..S..PP....P",
    ".P..P.PP....PP..S.H..H...SH..S.P.H....S...P....PP",
    ".P..P.PP....PP..SH...H..HSH..S....P...S...P....PP",
    ".P..P.PP...S....S.....HH..S.P..S....P.H..PP.H.P.P",
    ".P..P.PP...S....S....H...PS...HS....P.HH.PPP....P",
    ".P..P.PP...S....S....H.HH.S....S....P.H..PPP..P.P",
    ".P..P.PP...S....S....H.HH.S....S...PP....P.P..P.P",
    ".P..P.PP...S....S....HH..PS....S....P.H..PP.H.P.P",
    ".P..P.PP...S....S....HH.P.S....S....P.H..PP.H.P.P",
    ".P..P.PP...S....S....HHH..S....S....P..P.PP.H.P.P",
    ".P..P.PP...S....S....HHH..S....S....P.H..PP...PPP",
    ".P..P.PP...S....S....HHH..S....S....P.H..PPP..P.P",
    ".P..P.PP...S....S....HHH..S....S...PP....PP.H.P.P",
    ".P..P.PP..H.P...S...HH...SH..S.P..P...S...P....PP",
    ".P..P.PP..H.P...S...HH..PSH..S....P...S...P....PP",
    ".P..P.PP..H.P...SH...H...SH..S....P...S..PP....PP",
    ".P..P.PP..H.P...SH..HH...S...S...PP...S...P....PP",
    ".P..P.PP..H.PP..SH...H...SH..S....P...S...P....PP",
    ".P..P.PP..S.......PS.H.S......HHS...P.H..PPP....P",
    ".P..P.PP..S....H.P.S.H.S......H.S...P.H..PPP....P",
    ".P..P.PP..S...P....S.H.S.......HS...P.H..PPP....P",
    ".P..P.PP..S...P....S.H.SH......HS..PP....P.P.H..P",
    ".P..P.PP..S...P....S.HHS.......HS...P.H..PP....PP",
    ".P..P.PP.H..PP...SH..HSP..H.....S....S....P....PP",
    ".P..P.PPP....P....S..H.SH....H.P.S....S...PP....P",
    ".P..P.PPP....P....S..H.SH....H.P.S.P..S....P.H..P",
    ".P..P.PPP....P...HS....SH...P....S....S...PP....P",
    ".P..P.PPP....P...HS..H.SH.......PS....S...PP....P",
    ".P..P.PPP....P...HS..H.SH.......PS.P..S....P.H..P",
    ".P..P.PPP....P...HS..H.SH....P.H.S....S...PP....P",
    ".P..P.PPP....P...HS..H.SH...P....S.P..S....P.H..P",
    ".P..P.PPP....P...S...H..HPS...S........S..PP....P",
    ".P..P.PPP....P...S...H..HPS...S....P...S...P.H..P",
    ".P..P.PPP....P...S...H.HH.S...S........S..PP....P",
    ".P..P.PPP....P...S...H.HH.S...S....P...S...P.H..P",
    ".P..P.PPP....P...S...H.HHHS...S........PS.PP....P",
    ".P..P.PPP....P...S...H.HHHS...S.......SP..PP....P",
    ".P..P.PPP....P...S...H.HHHS...S......S.P..PP....P",
    ".P..P.PPP....P...S...H.S..S...H.S...P.HH..PP....P",
    ".P..P.PPP....P...S...HHH..S...S.P......S..PP....P",
    ".P..P.PPP....P...S...HHH..S...S.P..P...S...P.H..P",
    ".P..P.PPP....P...S...HP.H.S...S........S..PP....P",
    ".P..P.PPP....P...S...HP.H.S...S....P...S...P.H..P",
    ".P..P.PPP...PP...SH..H.S..H.....SH....S...PP....P",
    ".P..P.PPP.H..P...HS..H.S........PS....S...PP....P",
    ".P..P.PPP.H..P...HS..H.S........PS.P..S....P.H..P",
    ".P..P.PPP.P..P....S..H.SH.....HH.S....S...PP....P",
    ".P..P.PPP.P..P....S..H.SH....HH..S....S...PP....P",
    ".P..P.PS....PP...SH....S..H...H.S...P.H.P.PP....P",
    ".P..P.PSP....P...S.....HHHS...S.......HPP.PP....P",
    ".P..P.PSP....P...S.....HHHS...S......H.P.PPP....P",
    ".P.H..PP....PP...S...HS..HH...P.S.P..S....P....PP",
    ".P.H..PP....PP...SH..HS...HP..P.S....S....P....PP",
    ".P.H..PP....PP...SH..HS.P.H...P.S....S....P....PP",
    ".P.H..PP....PP...SH..HSP..H...P.S....S....P....PP",
    ".P.H..PP....PP..S....H...SH..S.P..P...S...P....PP",
    ".P.H..PP....PP..S.H..H...SH..SPP......S...P....PP",
    ".P.H..PP....PP..SH...H..HS...S...PP...S...P....PP",
    ".P.H..PP...S....S....HH..PS....S....P..P.PP.H.P.P",
    ".P.H..PP...S....S....HH..PS....S....P.H..PP...PPP",
    ".P.H..PP...S....S....HH..PS....S...PP....PP.H.P.P",
    ".P.H..PP...S....S....HH.P.S....S....P..P.PP.H.P.P",
    ".P.H..PP...S....S....HH.P.S....S....P.H..PP...PPP",
    ".P.H..PP...S....S....HH.P.S....S....P.H..PPP..P.P",
    ".P.H..PP...S....S....HH.P.S....S...PP....PP.H.P.P",
    ".P.H..PP...S....S....HHH..S....S....P..P.PP...PPP",
    ".P.H..PP...S....S....HHH..S....S....P..P.PPP..P.P",
    ".P.H..PP...S....S....HHH..S....S...PP....PP...PPP",
    ".P.H..PP...S....S....HHH..S....S...PP....PPP..P.P",
    ".P.H..PP...S....S....HP..PS....S....P.HH.PPP....P",
    ".P.H..PP...S....S....HP.H.S....S....P.H..PPP..P.P",
    ".P.H..PP...S....S....PH...S.P..S....P.H..PP.H.P.P",
    ".P.H..PP...S....S.P..HP.H.S....S....P.H..PPP....P",
    ".P.H..PP...S...PS....H...PS....S....P.H..PP.H.P.P",
    ".P.H..PP...S..P.S....H...PS....S....P.HH.PPP....P",
    ".P.H..PP..P.PP...S...HS..HH...P.S....S....P....PP",
    ".P.H..PP..S....H.P.S.H.S........S...P.H..PPP..P.P",
    ".P.H..PP..S....H.P.S.HPS........S...P.H..PPP....P",
    ".P.H..PP..S...P....S...S....P..HS...P.H..PPP....P",
    ".P.H..PP..S...P....S..HS....P..HS...P.H..PP....PP",
    ".P.H..PP..S...P....S.H.S........S...P.H..PPP.P..P",
    ".P.H..PP..S...P....S.H.S.......HS...P.H..PPP....P",
    ".P.H..PP..S...P....S.H.SH.......S..PP.P..P.P.H..P",
    ".P.H..PP..S...P....S.H.SH......HS...P..P.PPP....P",
    ".P.H..PP..S...P....S.H.SH......HS..PP....PPP....P",
    ".P.H..PP..S...P....S.H.SP.......S...P.H..PPP....P",
    ".P.H..PP..S...P....S.HHS........S...P.H..PP..P.PP",
    ".P.H..PP..S...P....S.HHSP.......S...P.H..PP....PP",
    ".P.H..PP..S...P..P.S.H.S........S...P.H..PPP....P",
    ".P.H..PP..S...P..P.S.H.SH.......S..PP....P.P.H..P",
    ".P.H..PP..S...P..P.S.HHS........S...P.H..PP....PP",
    ".P.H..PP..S...PP...S.H.S.......HS...P.H..PP....PP",
    ".P.H..PPP....P...SH..P..HHS.P.S........S..PP....P",
    ".P.H..PPP....P..H.S..HHS.......PPS....S...PP....P",
    ".P.H..PPP....P..HS...HH..PS...S.P......S..PP....P",
    ".P.H..PPP....P..HS...HH.P.S...S.P......S..PP....P",
    ".P.H..PPP..H.P...SH..P..H.S.P.S........S..PP....P",
    ".P.H..PPP.H..P...HS..HPS........PS....S...PP....P",
    ".P.H..PPP.H..P...S...HP.H.S...S.P......S..PP....P",
    "P....PP....S...HS.....HH..S....S.P.PP....PP.H.P.P",
    "P....PP...S....H.S....HH.S...HS....P....PPP.P..PP",
    "P....PP...S....H.S..P.HH.S...HS....P....PPP....PP",
    "P....PP...S....HS.....H..SH....S.H.PP.P..PP....PP",
    "P....PP...S....HS.....H..SH....S.H.PP.P..PPP....P",
    "P....PP...S....HS..H..H..SH....S...PP.P..PP....PP",
    "P....PP...S....P.H..P....S...SSH..HP..H.P.P....PP",
    "P....PP...S....P.H..P.S..S....SH..HP..H.P.P....PP",
    "P....PP...S....S....P....S....S...HP..H.P.P..P.PP",
    "P....PP...S....S....P....S....SH...P..H.PPP....PP",
    "P....PP...S....S....P....S....SH..HP..H.P.P....PP",
    "P....PP...S....S....P....SH...S...HP..H.P.P.HPP.P",
    "P....PP...S....S....P....SH...S...HP..H.P.P.PPH.P",
    "P....PP...S....S....P....SH...S...HP..H.P.PP.P..P",
    "P....PP...S....S....P....SH...SH...P..H.PPP.H.P.P",
    "P....PP...S....S....P....SH...SH...P..H.PPP.P.H.P",
    "P....PP...S....S....P....SH...SH...P..H.PPPP....P",
    "P....PP...S....S....P....SH...SH..HP..H.P.PP....P",
    "P....PP...S....S....P...HS....SH...P....PPP....PP",
    "P....PP...S....S....P...HS....SH..HP.P..P.P....PP",
    "P....PP...S....S....P...HSH...S....P..P.PPP.HH..P",
    "P....PP...S....S....P...HSH...SH...P....PPP.H.P.P",
    "P....PP...S....S....P...HSH...SH...P....PPPP....P",
    "P....PP...S....S....P...HSH...SH..HP.P..P.PP....P",
    "P....PP...S....S....P...PS....S...HP..H.P.P....PP",
    "P....PP...S....S....P...PSH...S....P..H.PPP..HH.P",
    "P....PP...S....S....P...PSH...S....P..H.PPP.HH..P",
    "P....PP...S....S....P...PSH...S...HP..H.P.P.H.P.P",
    "P....PP...S....S....P...PSH...S...HP..H.P.P.P.H.P",
    "P....PP...S....S....P...PSH...S...HP..H.P.PP....P",
    "P....PP...S....S...PP....S....SH...P..H.PPP..HH.P",
    "P....PP...S....S...PP....S....SH...P..H.PPP.HH..P",
    "P....PP...S....S...PP....S....SH..HP..H.P.P.H.P.P",
    "P....PP...S....S...PP....S....SH..HP..H.P.P.P.H.P",
    "P....PP...S....S...PP....S....SH..HP..H.P.PP....P",
    "P....PP...S....S...PP...HS....SH...P....PPP.HH..P",
    "P....PP...S....S...PP...PS....S...HP..H.P.P..HH.P",
    "P....PP...S....S...PP...PS....S...HP..H.P.P.HH..P",
    "P....PP...S....S..HH.....S....S.H..P..H.PPP..P.PP",
    "P....PP...S....S..HH.....S....SH...P..H.PPP.P..PP",
    "P....PP...S....S..HH.....SH...S....P....PPP.PPH.P",
    "P....PP...S....S..HH.....SH...S.H..P....PPP..P.PP",
    "P....PP...S....S..HH.....SH...S.H..P....PPPP.P..P",
    "P....PP...S....S..HH.....SP...SH...P..H.PPP....PP",
    "P....PP...S....S..HH....HS....SH...P....PPP.P..PP",
    "P....PP...S....S..HH....HSH...S....P..P.PPP....PP",
    "P....PP...S....S..HH....HSH...S....P..P.PPPP....P",
    "P....PP...S....S..HH....PS....S.H..P..H.PPP....PP",
    "P....PP...S....S.H.P.....S....SH...P..H.PPP.P.H.P",
    "P....PP...S....S.H.P.....S....SHH..P..H.PPP....PP",
    "P....PP...S....S.H.P.....S....SHH..P..H.PPPP....P",
    "P....PP...S....S.H.P....HS....SH...P....PPP.P.H.P",
    "P....PP...S....S.HH......S....S.H..P..H.PPP..P.PP",
    "P....PP...S....S.HH......S....SH...P..H.PPP.P..PP",
    "P....PP...S....S.HH......SH...S....P....PPP.PPH.P",
    "P....PP...S....S.HH......SH...S.H..P....PPP..P.PP",
    "P....PP...S....S.HH......SH...S.H..P....PPPP.P..P",
    "P....PP...S....S.HH......SP...SH...P..H.PPP....PP",
    "P....PP...S....S.HH.....HS....SH...P....PPP.P..PP",
    "P....PP...S....S.HH.....HSH...S....P..P.PPP....PP",
    "P....PP...S....S.HH.....HSH...S....P..P.PPPP....P",
    "P....PP...S....S.HH.....PS....S.H..P..H.PPP....PP",
    "P....PP...S....S.P..P....S....S...HP..H.P.P....PP",
    "P....PP...S....S.P..P....SH...S....P....PPP..HH.P",
    "P....PP...S....S.P..P....SH...S....P....PPP.HH..P",
    "P....PP...S....S.P..P....SH...S...HP..H.P.P.H.P.P",
    "P....PP...S....S.P..P....SH...S...HP..H.P.P.P.H.P",
    "P....PP...S....S.P..P....SH...S...HP..H.P.PP....P",
    "P....PP...S....S.P..P....SH...S...HP.P..P.P..HH.P",
    "P....PP...S....S.P..P....SH...S...HP.P..P.P.HH..P",
    "P....PP...S....S.P.H.....S....S.H..P..H.PPP....PP",
    "P....PP...S....S.P.H.....S.H..S...HP..H.P.P.P..PP",
    "P....PP...S....S.P.H.....SH...S....P....PPP.P.H.P",
    "P....PP...S....S.P.H.....SH...S....P..P.PPP..HH.P",
    "P....PP...S....S.P.H.....SH...S....P..P.PPP.HH..P",
    "P....PP...S....S.P.H.....SH...S.H..P....PPP....PP",
    "P....PP...S....S.P.H.....SH...S.H..P....PPP.H.P.P",
    "P....PP...S....S.P.H.....SH...S.H..P....PPPP....P",
    "P....PP...S....S.P.H.....SPH..S...HP..H.P.P....PP",
    "P....PP...S....S.P.H....HSH...S.H..PP....PP....PP",
    "P....PP...S....S.P.HH....S....S.H.PP..H.P.P....PP",
    "P....PP...S....S.P.HH....S.H..S....P..H.P.P.P..PP",
    "P....PP...S....S.P.HH....SPH..S....P..H.P.P....PP",
    "P....PP...S....S.P.PP....S....S...HP..H.P.P..HH.P",
    "P....PP...S....S.P.PP....S....S...HP..H.P.P.HH..P",
    "P....PP...S....SP........S....SHH..P..H.PPP....PP",
    "P....PP...S....SP........S.H..S.H.HP..H.P.P..P.PP",
    "P....PP...S....SP........SH...SH...P..H.PPP.P.H.P",
    "P....PP...S....SP........SH...SHH..P..H.PPPP....P",
    "P....PP...S....SP........SPH..SH..HP..H.P.P....PP",
    "P....PP...S....SP.......HSH...S....P..P.PPP..HH.P",
    "P....PP...S....SP.......HSH...S....P..P.PPP.HH..P",
    "P....PP...S....SP.......HSH...SH...P....PPP.P.H.P",
    "P....PP...S....SP.......HSH...SHH..P....PPP....PP",
    "P....PP...S....SP.......HSH...SHH..P....PPPP....P",
    "P....PP...S....SP.......PS.H..S.H.HP..H.P.P....PP",
    "P....PP...S....SP...H....S....SHH.PP..H.P.P....PP",
    "P....PP...S....SP...H....S.H..S.H..P..H.P.P..P.PP",
    "P....PP...S....SP...H....S.H..SH...P..H.P.P.P..PP",
    "P....PP...S....SP...H....SPH..SH...P..H.P.P....PP",
    "P....PP...S....SP...H...PS.H..S.H..P..H.P.P....PP",
    "P....PP...S....SPP.......S.H..S.H.HP..H.P.P....PP",
    "P....PP...S....SPP.......SH...S.H..P....PPP..HH.P",
    "P....PP...S....SPP.......SH...S.H..P....PPP.HH..P",
    "P....PP...S....SPP..H....S.H..S.H..P..H.P.P....PP",
    "P....PP...S....SS........S....HHH..PP.H.PPP....PP",
    "P....PP...S....SS.P......S....HHH..P..H.PPP....PP",
    "P....PP...S..P.S....P....S....SH...P..H.P.P....PP",
    "P....PP...S..P.S....P....SH...SH...P..H.P.P.H.P.P",
    "P....PP...S..P.S....P....SH...SH...P..H.P.P.P.H.P",
    "P....PP...S..P.S....P....SH...SH...P..H.P.PP....P",
    "P....PP...S..P.S....P...PSH...S....P..H.P.P..HH.P",
    "P....PP...S..P.S....P...PSH...S....P..H.P.P.HH..P",
    "P....PP...S..P.S...PP....S....SH...P..H.P.P..HH.P",
    "P....PP...S..P.S...PP....S....SH...P..H.P.P.HH..P",
    "P....PP...S..P.S..HH.....S....S.H..P..H.P.P..P.PP",
    "P....PP...S..P.S..HH.....S....SH...P..H.P.P.P..PP",
    "P....PP...S..P.S..HH.....SP...SH...P..H.P.P....PP",
    "P....PP...S..P.S..HH....PS....S.H..P..H.P.P....PP",
    "P....PP...S..P.S.H.P.....S....SH...P..H.P.P.P.H.P",
    "P....PP...S..P.S.H.P.....S....SHH..P..H.P.P....PP",
    "P....PP...S..P.S.H.P.....S....SHH..P..H.P.PP....P",
    "P....PP...S..P.S.HH......S....S.H..P..H.P.P..P.PP",
    "P....PP...S..P.S.HH......S....SH...P..H.P.P.P..PP",
    "P....PP...S..P.S.HH......SP...SH...P..H.P.P....PP",
    "P....PP...S..P.S.HH.....PS....S.H..P..H.P.P....PP",
    "P....PP...S..P.S.P..P....SH...S....P..H.P.P..HH.P",
    "P....PP...S..P.S.P..P....SH...S....P..H.P.P.HH..P",
    "P....PP...S..P.S.P.H.....S....S.H..P..H.P.P....PP",
    "P....PP...S..P.S.P.H.....SH...S....P..H.P.P.P.H.P",
    "P....PP...S..P.S.P.H.....SH...S.H..P..H.P.PP....P",
    "P....PP...S..P.SP........S....SHH..P..H.P.P....PP",
    "P....PP...S..P.SP........SH...SH...P..H.P.P.P.H.P",
    "P....PP...S..P.SP........SH...SHH..P..H.P.PP....P",
    "P....PP...S..P.SS........S....HHH..PP.H.P.P....PP",
    "P....PP...S..P.SS.P......S....HHH..P..H.P.P....PP",
    "P....PP...S.P..SP........S....SHH..P..HH.PP....PP",
    "P....PP...S.P..SP........S....SHH..P.HH..PP....PP",
    "P....PP...S.P..SS........S....HHH..P..H.PPP....PP",
    "P....PP...S.P..SS........S....HHH..PP.H..PP....PP",
    "P....PP...S.PP.SP........S....SHH..P..HH..P....PP",
    "P....PP...S.PP.SS........S....HHH..P..H.P.P....PP",
    "P....PP..H.S...HS.....H..PS....S...PP....PP.H.P.P",
    "P....PP..HH..P.S.HH......S..P.S....P..S.P.P....PP",
    "P....PP..HH..P.S.HH...P..S....S....P..S.P.P....PP",
    "P....PP..HH..P.SHS.......SP...S....P..H.P.P....PP",
    "P....PP..S.....H..S...HH..S.P.HS...P....PPPP....P",
    "P....PP.P.H..P.SHHH......S....S....P..S.P.P....PP",
    "P....PP.P.H.P...S...H.H..S...H.S..PP..S...P....PP",
    "P....PP.P.H.P...S.H...H..S...H.S...P..S..PP....PP",
    "P....PP.P.H.P..SHHH......S....S....P..S..PP....PP",
    "P....PP.P.H.PP..S.H...H..S...H.S...P..S...P....PP",
    "P....PP.P.H.PP.SHHH......S....S....P..S...P....PP",
    "P....PP.P.S....P.H..S.H..S....SH...P..H.P.P....PP",
    "P....PP.P.S.P..S....P....S....SH..HP..HH..P....PP",
    "P....PP.S.S....P.H..P....S....SH..HP..H.P.P....PP",
    "P....PPP..H.P..HSH.......S...P.H..S...S...PP...PP",
]

if __name__ == "__main__":
    audit()
