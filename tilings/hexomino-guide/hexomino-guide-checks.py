"""Checks for the hexomino constructions submitted by Manas Agarwal.
I used OpenAI Codex to find the arrangements, work out the arguments
and run the checks. Names follow Michael Keller's Guide to Hexominoes.

Run with Python 3.10 or later, standard library, without -O:
    python hexomino-guide-checks.py

To compare the exhaustive C# search with the four outlines below, run:
    python hexomino-guide-checks.py pair7.txt triple10.txt

A slash separates rows, a dot is an empty square. Each letter is a
different piece, so upper and lower case are different. The upper left
cell is (0,0). The top row of the tabbed board includes the upper tabs.
The two grids of each Nebula solution are complementary. Overlay
them to see the two copies of every letter, one from each grid.
"""

from sys import argv
from itertools import product, combinations
from collections import Counter
from pathlib import Path


def cells(data):
    return {
        (x, y): c
        for y, row in enumerate(data.split("/"))
        for x, c in enumerate(row)
        if c != "."
    }


def adj(U, corner=False):
    steps = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    if corner:
        steps += list(product((1, -1), repeat=2))
    return {(x + i, y + j) for x, y in U for i, j in steps} - set(U)


def regions(U):
    U = set(U)
    S = []
    while U:
        L = [U.pop()]
        for p in L:
            for q in adj([p]):
                if q in U:
                    U.remove(q)
                    L.append(q)
        S.append(frozenset(L))
    return sorted(S, key=len)


def shift(P, a, b):
    return frozenset((x + a, y + b) for x, y in P)


def normal(P):
    a, b = map(min, zip(*P))
    return shift(P, -a, -b)


def turn(P):
    return {
        normal({(a * x, b * y) for p in P for x, y in [p if u else p[::-1]]})
        for a, b, u in product([-1, 1], [-1, 1], [0, 1])
    }


def cls(P):
    return min(tuple(sorted(v)) for v in turn(P))


def box(P):
    x, y = map(max, zip(*normal(P)))
    return x + 1, y + 1


def table():
    shapes = {i: turn(cells(t)) for i, t in templates.items()}
    entire = {((0, 0),)}
    for k in range(5):
        entire = {cls(set(P) | {q}) for P in entire for q in adj(P)}
    assert len(entire) == len(shapes) == 35
    assert entire == {cls(cells(t)) for t in templates.values()}
    assert sum(map(len, shapes.values())) == 216
    return shapes


def read(s):
    rows = s.split("/")
    assert all(len(r) == len(rows[0]) for r in rows)
    D = cells(s)
    assert set(D.values()) <= set(pieces)
    for letter in set(D.values()):
        P = {p for p, t in D.items() if t == letter}
        assert normal(P) in pieces[letter]
    return D


def count_middle():
    groups = {}
    for t, forms in pieces.items():
        m = min(sum(y + d == 1 for x, y in P) for P in forms for d in range(4 - box(P)[1]))
        groups.setdefault(m, []).append(t)
    total = sum(k * len(G) for k, G in groups.items())
    print("Minimum middle row use")
    for k in sorted(groups):
        print(k, " ".join(sorted(groups[k])))
    assert total == 79
    # Even an end tab in the middle row increases the available
    # length by at most one. Use three per tab as a uniform allowance.
    assert max(n for n in range(71) if 79 <= n + 3 * (210 - 3 * n)) == 68


def check_tabs():
    D = read(tabbed)
    assert len(D) == 210
    block = set(product(range(68), range(1, 4)))
    assert block <= D.keys()
    tabs = D.keys() - block
    assert len(tabs) == 6 and tabs <= adj(block)
    assert all(not adj([p], True) & tabs for p in tabs)
    print("3 by 68, tab cells in the five-row diagram", sorted(tabs))


def all_layers(U):
    # List every allowed placement on this particular outline.
    w, h = box(U)
    paths = []
    for t, V in pieces.items():
        for P in V:
            a, b = box(P)
            for x in range(w - a + 1):
                for y in range(h - b + 1):
                    R = shift(P, x, y)
                    if R <= U:
                        paths.append((t, R))
    C = Counter()

    def tile(Z, used):
        if len(Z) == 0:
            C["".join(sorted(used))] += 1
            return
        p = min(Z)
        for t, R in paths:
            if p in R and t not in used and R <= Z:
                tile(Z - R, used | {t})

    tile(U, set())
    return C


def count_sets(C, k):
    # A stack is an unordered collection of disjoint sets of letters.
    # Filter the later choices each time. Count with no geometric weights.
    def visit(L, r):
        if r == 0:
            return 1
        if len(L) < r:
            return 0
        if r == 1:
            return len(L)
        if len(set().union(*L)) < r * len(L[0]):
            return 0
        return sum(
            visit([V for V in L[i + 1 :] if V.isdisjoint(S)], r - 1)
            for i, S in enumerate(L[: len(L) - r + 1])
        )

    return visit(list(map(set, C)), k)


def check_towers():
    outlines = {12: {}, 18: {}}
    for j, (T, expected) in enumerate(
        zip(stacks, [(8, 8, 2), (87, 86, 79), (76, 75, 2), (88, 86, 9)])
    ):
        U = set(cells(T[0]))
        C = all_layers(U)
        codes = set()
        used = set()
        for t in T:
            D = read(t)
            assert set(D) == U
            group = set(D.values())
            assert group.isdisjoint(used)
            used.update(group)
            code = "".join(sorted(group))
            assert code in C
            codes.add(code)
        k = 7 if j == 0 else 10
        assert len(T) == len(codes) == k
        status = sum(C.values()), len(C), count_sets(C, k)
        assert status == expected and count_sets(C, k + 1) == 0
        print("Outline", j + 1, "tilings, groups and stacks", status)
        outlines[len(U)][cls(U)] = set(C)
    assert len(outlines[12]) == 1 and len(outlines[18]) == 3
    return outlines


def compare(path, known):
    found = set()
    for row in Path(path).read_text().splitlines():
        left, right = row.split("/")
        shape = set()
        for z in map(int, left.split()):
            x = (z + 20) % 40 - 20
            shape.add((x, (z - x) // 40))
        key = cls(shape)
        found.add(key)
        used = 0
        groups = list(map(int, right.split()))
        assert len(groups) == (7 if len(key) == 12 else 10)
        for m in groups:
            assert m < 1 << 35 and not used & m
            used |= m
            code = "".join(sorted(t for i, t in enumerate(letter_order) if m >> i & 1))
            assert code in known[key]
    assert found == known.keys()
    print("All outline classes and layer masks agree in", path)


def check_swiss(kind, s):
    D = read(s)
    W, H = box(D)
    holes = regions(set(product(range(W), range(H))) - set(D))
    assert len(regions(D)) == 1
    for Z in holes:
        assert all(0 < x < W - 1 and 0 < y < H - 1 for x, y in Z)
    assert all(not (adj(P, True) & Q) for P, Q in combinations(holes, 2))
    diff = pieces.keys() - set(D.values())
    if kind == "domino":
        (t,) = diff
        assert sum((x + y) % 2 for x, y in cells(templates[t])) != 3
    else:
        assert not diff
    if kind in ("domino", "straight", "bent"):
        chip = {"domino": "##", "straight": "###", "bent": "##/#."}[kind]
        assert all(normal(P) in turn(cells(chip)) for P in holes)
    elif kind == "squares":
        assert all(box(P) == (a, a) and len(P) == a * a for a, P in enumerate(holes, 1))
    elif kind == "progressive":
        assert [len(P) for P in holes] == list(range(1, len(holes) + 1))
    else:
        raise ValueError(kind)
    print(W, "by", H, len(holes), kind, "holes, omitted", "".join(diff) or "none")


def check_farms():
    groups = {}
    for k, S in pieces.items():
        m = min(sum(y < 3 for x, y in P) for P in S)
        groups.setdefault(m, []).append(k)
    floor = sum(m * len(K) for m, K in groups.items())
    assert floor == 160
    for m in sorted(groups):
        print("First three layers", m, "".join(sorted(groups[m])))
    for inner, side, s in farms:
        D = read(s)
        assert len(D) == 210 and len(regions(D)) == 1
        w, h = box(D)
        assert min(x for x, y in D) == min(y for x, y in D) == 0
        world = set(product(range(-1, w + 1), range(-1, h + 1)))
        outside, gap = sorted(regions(world - D.keys()), key=lambda P: (-1, -1) not in P)
        assert (-1, -1) in outside
        if inner:
            assert len(gap) == side**2 and box(gap) == (side, side)
            border = adj(gap)
            assert 12 * (side + 2) < floor <= 12 * (side + 3)
        else:
            assert w == h == side
            border = {
                (x, y)
                for x, y in product(range(side), repeat=2)
                if min(x, y) == 0 or max(x, y) == side - 1
            }
            assert len(gap) == side**2 - 210
            assert 12 * (side - 4) < floor <= 12 * (side - 3)
        assert border <= D.keys() and {D[p] for p in border} == set(pieces)
        print(
            "Inside" if inner else "Outside",
            side,
            "all pieces touch along edges, single enclosure of",
            len(gap),
        )


def check_waffles():
    for number, expected, s in waffles:
        side = 1 + (number - 64) // 2
        gap = 1 + (number - 64) % 2
        pitch = side + gap
        D = read(s)
        assert set(D.values()) == set(pieces)
        w, h = box(D)
        world = set(product(range(-1, w + 1), range(-1, h + 1)))
        assert len(regions(D)) == 1
        outside, *holes = sorted(regions(world - D.keys()), key=lambda P: (-1, -1) not in P)
        assert (-1, -1) in outside and len(holes) == expected
        origins = set()
        for P in holes:
            assert (
                box(P) == (side, side) and len(P) == side * side and adj(P, True) <= D.keys()
            )
            x, y = map(min, zip(*P))
            origins.add((x % pitch, y % pitch))
        assert len(origins) == 1
        assert {D[p] for P in holes for p in adj(P)} == set(pieces)
        if gap == 2:
            assert expected * (4 * side + 4) <= 210
        if gap == 1:
            caps = {}
            for t, T in templates.items():
                # A grid square hit by even one cell of this piece cannot be a hole.
                best = 0
                for i, j in product(range(pitch), repeat=2):
                    P = shift(cells(T), i, j)

                    def slot(x, y):
                        if x % pitch < side and y % pitch < side:
                            return x // pitch, y // pitch

                    blocked = {slot(x, y) for x, y in P} | {None}
                    contacts = sum(slot(x, y) not in blocked for z in P for x, y in adj({z}))
                    best = max(best, contacts)
                caps[t] = best
            if side == 1:
                assert (
                    Counter(caps.values()) == {3: 1, 4: 7, 5: 11, 6: 10, 8: 6}
                    and sum(caps.values()) == 194
                )
            else:
                assert (
                    Counter(caps.values()) == {3: 2, 4: 6, 5: 9, 6: 6, 7: 2, 8: 7, 10: 3}
                    and sum(caps.values()) == 211
                )
            print("Contact limits by piece", caps)
        print("Waffle", number, expected, "holes of side", side, "and spacing", gap)


def check_loops():
    singles = {a for a, s in templates.items() if sum((x + y) % 2 for x, y in cells(s)) != 3}
    assert len(singles) == 11 and set(loops) == singles
    for t, L in loops.items():
        assert len(L) == 17
        viewed = set()
        used = set()
        for j, (a, b) in enumerate(L):
            A, B = map(read, (a, b))
            assert A.keys() == B.keys() and len(A) == 12
            W, H = box(A)
            full = set(product(range(-1, W + 1), range(-1, H + 1)))
            assert len(regions(A)) == len(regions(full - A.keys())) == 1
            key = cls(A)
            assert key not in viewed
            viewed.add(key)
            pair = set(A.values())
            assert not used & pair
            assert len(pair & singles) in (0, 2)
            used |= pair
            assert set(B.values()) == set(cells(L[(j + 1) % len(L)][0]).values())
        assert pieces.keys() - used == {t}
    print("17-pair loops, all eleven omitted letters", " ".join(sorted(loops)))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O.")
    count_middle()
    for W, H, A, B in nebula:
        check_pairs(W, H, A, B)
    check_narrow()
    check_loops()
    check_waffles()
    check_tabs()
    T = check_towers()
    if len(argv) > 1:
        if len(argv) != 3:
            raise ValueError("Give both files or neither.")
        compare(argv[1], T[12])
        compare(argv[2], T[18])
    for k, s in swiss:
        check_swiss(k, s)
    check_farms()


def reflects(P):
    for i in range(4):
        yield normal({(x, -y) for x, y in P})
        P = {(-y, x) for x, y in P}


def check_pairs(W, H, front, back):
    # The two drawings use complementary sets of cells.
    A = read(front)
    B = read(back)
    assert set(A.values()) == set(B.values()) == set(pieces)
    assert not A.keys() & B.keys()
    assert A.keys() | B.keys() == set(product(range(W), range(H)))
    for t in pieces:
        P = {p for p in A if A[p] == t}
        Q = {p for p in B if B[p] == t}
        assert normal(Q) in reflects(P)
        assert adj(P) & Q
    print(W, "by", H, "has all 35 adjacent mirror pairs")


def narrow_pairs():
    # All pairs that fit across a four-cell strip. Take one
    # element at every orientation, then put the other next to
    # any edge in one of the four reflected orientations.
    for t in pieces:
        S = set()
        for A in pieces[t]:
            for B in set(reflects(A)):
                for x, y in adj(A):
                    for u, v in B:
                        Q = shift(B, x - u, y - v)
                        if Q & A:
                            continue
                        Z = normal(A | Q)
                        if box(Z)[0] <= 4:
                            S.add(Z)
        for Z in S:
            for i in range(5 - box(Z)[0]):
                yield t, shift(Z, i, 0)


def check_narrow():
    # Imagine copies of the whole 4 by 105 tiling stacked
    # end to end. Look four rows above and below the K pair.
    band = 4
    catalog = list(narrow_pairs())
    targets = [P for t, P in catalog if t == "K"]
    assert len(targets) == 18

    # Encode the longer strip using bit 4*y+x at a cell, shifting
    # row zero far enough down to allow neighbours to protrude.
    def encode(P):
        return sum(1 << (4 * (y + 16) + x) for x, y in P)

    def visit(left, occupied, used):
        if not left:
            return True
        # Choose a cell with the fewest options. Reject repeated
        # letters and overlap anywhere, even outside the band.
        choice = None
        for i in order:
            if not left >> i & 1:
                continue
            choices = [(t, V) for t, V in live[i] if t not in used and not occupied & V]
            if not choices:
                return False
            if choice is None or len(choices) < len(choice):
                choice = choices
        for t, V in choice:
            if visit(left & ~V, occupied | V, used | {t}):
                return True
        return False

    height = max(box(Z)[1] for Z in targets) + band
    cover = {4 * (y + 16) + x: [] for x in range(4) for y in range(-band, height)}
    for t, Z in catalog:
        if t == "K":
            continue
        for j in range(1 - band - box(Z)[1], height):
            M = encode(shift(Z, 0, j))
            for x, y in Z:
                if -band <= y + j < height:
                    cover[4 * (y + j + 16) + x].append((t, M))
    for Z in targets:
        block = encode(product(range(4), range(-band, box(Z)[1] + band)))
        order = sorted(
            cover, key=lambda i: min(abs(x - i % 4) + abs(y + 16 - i // 4) for x, y in Z)
        )
        K = encode(Z)
        live = {
            i: [(t, V) for t, V in L if not V & K]
            for i, L in cover.items()
            if (block ^ K) >> i & 1
        }
        assert not visit(block ^ encode(Z), encode(Z), set())
    print("4 by 105 excluded. None of the", len(targets), "K pair positions extends.")


letter_order = "ILynVYPNWtfzCpDMGSwmBHJQTFRZuUOxAKX"
templates = {
    "A": ".#./###/#.#",
    "B": "#/###/##",
    "C": "##/#/##/#",
    "D": ".#/##/##/#",
    "F": ".##/##/.#/.#",
    "f": ".###/##/.#",
    "G": "##/#/##/.#",
    "H": "#/###/#.#",
    "I": "######",
    "J": "..#/###/.#/.#",
    "K": ".#/.##/##/.#",
    "L": "#/#/#/#/##",
    "M": "#/##/###",
    "m": "##/.##/..##",
    "N": "#/#/##/.#/.#",
    "n": "#/##/.#/.#/.#",
    "O": "##/##/##",
    "P": "##/##/#/#",
    "p": "#/##/##/#",
    "Q": "##/##/.##",
    "R": ".##/.#/##/.#",
    "S": ".##/.#/##/#",
    "T": "###/.#/.#/.#",
    "t": "####/.#/.#",
    "U": "#..#/####",
    "u": "#/#.#/###",
    "V": "#/#/#/###",
    "W": "#/#/##/.##",
    "w": "#/##/.##/.#",
    "X": ".#/###/.#/.#",
    "x": ".#/###/##",
    "Y": ".#/.#/##/.#/.#",
    "y": ".#/##/.#/.#/.#",
    "Z": "##/.#/.#/.##",
    "z": "##/.#/.###",
}

# Tabbed strip
tabbed = (
    "..................x..................................Z.............T/"
    "MMMmmGGGVVVVOOuuwxxxHHXIIIIIIFzzznnnnSSWBppppAANNNfffZZZZLLLLLRtTTTT/"
    "MMmmCGCGGPPVOOuwwwxxHXXXXYFFFFzUnnUSSSWWBBppJJAAyNNNffQQZLKRRRRtDDDT/"
    "MmmCCCCPPPPVOOuuuwwHHHXYYYYYFzzUUUUSWWWBBBJJJAAyyyyyfQQQKKKKRttttDDD/"
    "............................................J........Q...K.........."
)

# One stack for each successful outline
stacks = [
    [
        "VVV./VAA./V.AA/VAA.",
        "CRR./CCR./C.RR/CCR.",
        "PPF./PPF./P.FF/PFF.",
        "OOO./OOO./G.GG/GGG.",
        "UUK./UKK./U.KK/UUK.",
        "MMM./MMf./M.ff/fff.",
        "zzz./uuz./u.zz/uuu.",
    ],
    [
        "BBAA./BBBAA/BFAA./FFFF./F....",
        "CCCC./CGCGG/TGGG./TTTT./T....",
        "LLDR./LDDRR/LDDR./LDRR./L....",
        "Yfff./YHHff/YYHf./YHHH./Y....",
        "uuuK./uJuKK/uJKK./JJJK./J....",
        "MMMX./MMXXX/MQQX./QQQX./Q....",
        "PPPP./PPNNN/NNNZ./ZZZZ./Z....",
        "nnnn./VVVnn/VOOO./VOOO./V....",
        "yWxx./yWxxx/yWWx./yyWW./y....",
        "pppp./tppzz/tttz./tzzz./t....",
    ],
    [
        "VVVV./VwAA./VwwAA/wwAA./w....",
        "UUUU./UDBU./DDBBB/DDBB./D....",
        "MMMF./MMmF./MmmFF/mmFF./m....",
        "yGGK./yGKK./yGGKK/yyGK./y....",
        "Yzzz./YHHz./YYHzz/YHHH./Y....",
        "uuuX./uJuX./uJXXX/JJJX./J....",
        "LLWW./LWWx./LWxxx/LWxx./L....",
        "OOQQ./OOQQ./OORQQ/RRRR./R....",
        "PPPP./nnPP./Tnnnn/TTTT./T....",
        "pppp./tppf./tttff/tfff./t....",
    ],
    [
        "Y.../YBBB/YYBB/YABA/YAAA/..A.",
        "C.../CCxx/Cxxx/CCxF/FFFF/..F.",
        "T.../TTTT/TQQD/QQDD/QQDD/..D.",
        "Z.../ZZZZ/GGGZ/GKGG/KKKK/..K.",
        "f.../fVVV/fffV/HfHV/HHHV/..H.",
        "t.../tttp/tJpp/tJpp/JJJp/..J.",
        "L.../LNPP/LNPP/LNNP/LLNP/..N.",
        "W.../WMMM/WWMM/RWWM/RRRR/..R.",
        "z.../zzzn/OOzn/OOzn/OOnn/..n.",
        "y.../yuuu/yuXu/yyXu/yXXX/..X.",
    ],
]

# Enclosed holes
swiss = [
    ("domino",
     "CCCCfffGGGyyyyy/"
     "C.Cff.GG.G.y..F/"
     "H.H.f.BB.X.FFFF/"
     "HHH.RBBBXXXX.FD/"
     "H.RRRR.B.X.K.DD/"
     "T.R..w.A.A.KKDD/"
     "TTTTwwwAAAKK.Dp/"
     "T..wwW..A..K.pp/"
     "UUUU.WWIIIIIIpp/"
     "U..U.JWWW..Z..p/"
     "uuuJJJ..ZZZZVVV/"
     "u.u..JJzZ..Y..V/"
     "u.NNNzzztYYYYYV/"
     "NNN..z..t..Q..V/"
     "P.OOOztttQQQMMM/"
     "P.OOOS..tQQmmMM/"
     "PPL..SSSnn..mmM/"
     "PPLLLLLSSnnnnmm"
    ),
    ("straight",
     "GGfffXWWWBBB/"
     "Gff.XXXXWWBB/"
     "GGf.FX...WBR/"
     "YGK.FFFFRRRR/"
     "YKKJJF...R.y/"
     "YYKKJJJMMM.y/"
     "Y.K.J...MM.y/"
     "Y.u.zzzQQMyy/"
     "u.u.z.QQ...y/"
     "uuuzz.QQVVVV/"
     "t...A.A...ZV/"
     "tttDAAAZZZZV/"
     "t.DD.A.Z...H/"
     "t.DD.N.SSHHH/"
     "U.DU.N.S.HxH/"
     "UUUUNNSS.xxx/"
     "T...N.SC.Cxx/"
     "TTTTN.CCCC.I/"
     "T...w.PPPP.I/"
     "OOOwwwPPpp.I/"
     "OOOmmwwppppI/"
     "L...mmnn...I/"
     "LLLLLmmnnnnI"
    ),
    ("bent",
     "BBBGGfffWWWVVVV/"
     "BB..G..ff.WW..V/"
     "zB.GG.JfX..W.FV/"
     "zzzGJJJXXXXFFFF/"
     "UUz..J..X..R..F/"
     "U.zK.Jx.H.HRR.t/"
     "U..KKxxxHHHRttt/"
     "UUKK..xxH.RR..t/"
     "M..K.SS.Z..ww.t/"
     "MM.SSS..ZZZZwww/"
     "MMMS.CCCC..Z.wY/"
     "u..T..C.CA.A..Y/"
     "u.uTTTT..AAAmYY/"
     "uuuT..nnnnAmm.Y/"
     "L..y.nnNNNmm..Y/"
     "L.pyyNNN..mPPPP/"
     "Lppy.DDD.QQ..PP/"
     "Lppy..DDDQQ.OOO/"
     "LLpyIIIIIIQQOOO"
    ),
    ("progressive",
     "MMMGGGRRBBB/"
     "MMGG.GR..BB/"
     "M....RR..BI/"
     "t.....R...I/"
     "t.....F...I/"
     "tttFFFF...I/"
     "t....FK..JI/"
     "W....KK..JI/"
     "W.....KKJJJ/"
     "WW...XK...J/"
     "nWWXXXX...V/"
     "n....X....V/"
     "n....ZZVVVV/"
     "nn...Z....f/"
     "Tn...Z....f/"
     "TTTTZZQQfff/"
     "T.....QQ.fL/"
     "Y....QQ...L/"
     "Y....w....L/"
     "YYuuww....L/"
     "Y..u.wwSSLL/"
     "Yuuu..w.SSS/"
     "H.H...N...S/"
     "HHH...N...z/"
     "H.AA..NN..z/"
     "C..AAxxNzzz/"
     "CCAAxxxNz.y/"
     "C....x....y/"
     "CC..mDDD..y/"
     "PPPPmmDDDyy/"
     "PP...mm...y/"
     "OOO.ppmU..U/"
     "OOOppppUUUU"
    ),
]

# Square farms
farms = [
    (True, 11,
     "..........I........./"
     "........n.IY......../"
     "......RRnnIYGGZZ..../"
     "....AAROOnIYYGZVVVV./"
     "..wAARROOnIYGGZVuuu./"
     ".wwwAAROOnIYGZZVuJu./"
     "NNNww...........uJJJ/"
     ".FNNN...........JJK./"
     ".FFFF...........KKKK/"
     "..Fxx...........HKH./"
     "..xxx...........HHH./"
     "..CxC...........HDDD/"
     ".CCCC...........DDDT/"
     ".UUUU...........TTTT/"
     ".UppU...........WWWT/"
     ".pppp...........QQWW/"
     ".tttt...........zQQW/"
     "..tMMMmXBBBSPLyfzQQ./"
     "..tMMmmXBBSSPLyfzzz./"
     "...MmmXXXBSPPLyfffz./"
     "....m..X.SSPPLyyf.../"
     "............LLy....."
    ),
    (False, 17,
     "BBAACCLIUUQQzVMMM/"
     "BBBAACLIUQQQzVmMM/"
     "BRAACCLIUQzzzVmmM/"
     "RRRR.CLIUUzVVVwmm/"
     "WWWR.LLI.....wwwm/"
     "OOWW...I......Xww/"
     "OOfW.........XXXX/"
     "OOff..........XPP/"
     "fffT.........PPPP/"
     "TTTT........YYYYY/"
     "NNNT..........YJJ/"
     "SSNNN........JJJu/"
     "tSSS...n.y....uJu/"
     "tttS.KGnnyyDFZuuu/"
     "tHHxKKGGnyDDFZZZZ/"
     "tHxxxKKGnyDDFFppZ/"
     "HHHxxKGGnyDFFpppp"
    ),
]

# Mirror pairs. One copy in each of the two complementary grids.
nebula = [
    (6, 70,
     (
      "...uuu/"
      "...uKu/"
      "...KKu/"
      "....KK/"
      "...HKH/"
      ".Z.HHH/"
      "NZZZZH/"
      "N...Z./"
      "NN..../"
      "tN..../"
      "tN..W./"
      "tttWW./"
      "tWWW../"
      "....UU/"
      ".....U/"
      ".zzz.U/"
      ".z.FUU/"
      "zz.F../"
      "...FF./"
      "..FF../"
      ".....Y/"
      "...GGY/"
      "...GYY/"
      "P.xGGY/"
      "PxxxGY/"
      "PPxx../"
      "PP..../"
      "..X.../"
      "..X.J./"
      ".XXXJ./"
      "..XJJJ/"
      "....AJ/"
      "...AAA/"
      "...AfA/"
      "L..fff/"
      "L....f/"
      "L....f/"
      "L...QQ/"
      "LL..QQ/"
      "...QQS/"
      "...SSS/"
      "..SSww/"
      "..wwwM/"
      "...wMM/"
      "...MMM/"
      "....../"
      "p..m../"
      "pp.mm./"
      "pp..mm/"
      "pCC..m/"
      "..CB../"
      ".CCBBB/"
      "..CBB./"
      "..D.../"
      "..DD../"
      "..DDRR/"
      "...DR./"
      "I..RR./"
      "I...R./"
      "I..n../"
      "I.Tn.y/"
      "I.Tnyy/"
      "I.Tnny/"
      ".TTTny/"
      ".....y/"
      ".VVV../"
      "OOOV../"
      "OOOV../"
      "...V../"
      "......"
     ),
     (
      "uuu.../"
      "uNu.../"
      "uNK.../"
      "NNKK../"
      "NKK.../"
      "N.K.../"
      "....../"
      ".ZZH.H/"
      "..ZHHH/"
      "..ZHUU/"
      "..ZZ.U/"
      ".....U/"
      "....UU/"
      "tWWW../"
      "tttWW./"
      "t...W./"
      "t.z.../"
      "..z.GG/"
      "zzz..G/"
      "zF..GG/"
      "FFFFG./"
      "Fxx.../"
      "xxx.../"
      ".x..../"
      "....../"
      "....JY/"
      "..JJJY/"
      "PP.JYY/"
      "PP.J.Y/"
      "P....Y/"
      "PX..../"
      "XXXX../"
      "AXA.../"
      "AAA.../"
      ".Af.../"
      ".fffQ./"
      ".fQQQ./"
      ".fQQ../"
      "..SS../"
      "LLS.../"
      "LSS.../"
      "LS..../"
      "Lw..../"
      "Lww.../"
      "wwp.../"
      "wppMMM/"
      ".pp.MM/"
      "..p..M/"
      "..mm../"
      "...mm./"
      "CC..mm/"
      "C...../"
      "CC...B/"
      "CD.BBB/"
      "DD..BB/"
      "DD..../"
      "DRR..n/"
      ".IR..n/"
      ".IRR.n/"
      ".IR.nn/"
      ".I..n./"
      ".I..../"
      ".I..../"
      "T...../"
      "TTTTy./"
      "T...yy/"
      "....yV/"
      "....yV/"
      "OOO.yV/"
      "OOOVVV"
     ),
    ),
    (7, 60,
     (
      ".yyyyy./"
      "..y..../"
      ".nTTTA./"
      ".nnTAAA/"
      "..nTA.A/"
      "..nT.../"
      ".Rn..X./"
      ".RR.XXX/"
      ".R...XY/"
      "RR...XY/"
      ".....YY/"
      ".FF..WY/"
      "FF..WWY/"
      "fFWWW../"
      "fF...../"
      "fff..../"
      "Sf...../"
      "SS...../"
      "tS..H.H/"
      "tSS.HHH/"
      "ttt...H/"
      "tz...../"
      ".zzz.UU/"
      "...z..U/"
      "...z..U/"
      ".....UU/"
      "xx.J.CC/"
      "xxxJ..C/"
      ".xJJJCC/"
      "....J.C/"
      "......./"
      "....NNN/"
      "p.NNNQQ/"
      "pp.ZZQQ/"
      "pp.ZQQ./"
      "p..Z.../"
      "u.ZZ.../"
      "u.u..../"
      "uuu.DDD/"
      "...DDD./"
      ".G.GG../"
      ".GGGK../"
      "...KK../"
      "....KK./"
      "....K../"
      "...PP../"
      "m..PPLL/"
      "mm..P.L/"
      ".mmBP.L/"
      ".ImBB.L/"
      ".IBBB.L/"
      ".I...../"
      ".I...../"
      ".I.w..V/"
      ".Iwww.V/"
      ".wwVVVV/"
      "......./"
      "..OO..M/"
      "..OO.MM/"
      "..OOMMM"
     ),
     (
      "y.....T/"
      "yy.TTTT/"
      "y.....T/"
      "y....../"
      "yn...A./"
      "nn..AAA/"
      "n..XA.A/"
      "n..X.../"
      "n.XXX../"
      "..RXW../"
      "RRRRW../"
      "R..WW../"
      "..WW.../"
      ".....FY/"
      "..FFFFY/"
      "...fFYY/"
      "..fffHY/"
      "..fHHHY/"
      "..fH.H./"
      "...S.../"
      "...SSS./"
      "..zzzSS/"
      "t...z../"
      "ttt.zz./"
      "txx.UU./"
      "txxxU../"
      "..x.U../"
      "....UU./"
      "p....../"
      "ppJC.C./"
      "ppJCCCC/"
      "pJJJ.../"
      ".J...../"
      "..N..../"
      "..N...Q/"
      ".NN.QQQ/"
      ".N..QQZ/"
      ".N.ZZZZ/"
      "...Z.../"
      "uuu...D/"
      "u.u..DD/"
      "u....DD/"
      "GGG..DP/"
      "GKGG..P/"
      "KKKK.PP/"
      "mmK..PP/"
      ".mm..../"
      "..mm.L./"
      "I....L./"
      "I....L./"
      "I....L./"
      "I.BBLLw/"
      "I.BBBww/"
      "I.B.ww./"
      "V....w./"
      "V....../"
      "VVVVMMM/"
      "OO..MM./"
      "OO..M../"
      "OO....."
     ),
    ),
    (10, 42,
     (
      "YYYYYnnnn./"
      "..Y.nnSS../"
      "....SSS.../"
      "...ASZZ.../"
      "..AAAZ..../"
      "..AXAZ..../"
      "...XZZ.GGG/"
      "H.XXXKGGDG/"
      "HHHXKK..DD/"
      "H.H..KK.DD/"
      "t....K...D/"
      "t........./"
      "tttJ....../"
      "tQQJ....../"
      "QQJJJ....W/"
      "QQ..J...WW/"
      "..m...WWW./"
      "..mm..fff./"
      "F..mmff.../"
      "FFFFm.fC.C/"
      "BF....CCCC/"
      "BBB..x..../"
      "BB..xxx.../"
      ".....xx.../"
      "w........./"
      "ww..T...../"
      "Nww.T.R.PP/"
      "Nw..T.RRPP/"
      "NN.TTTR..P/"
      "uN..URRU.P/"
      "uNu.UUUU../"
      "uuu......./"
      "...VVVVz../"
      "...Vp..z../"
      "...Vpp.zzz/"
      "y..Lpp...z/"
      "y..Lp....M/"
      "y..L....MM/"
      "yy.L...MMM/"
      "y..LL...OO/"
      "........OO/"
      "IIIIII..OO"
     ),
     (
      ".........n/"
      "YA.A....Sn/"
      "YAAA...SSn/"
      "YYA....Snn/"
      "YX....SSnZ/"
      "YX....ZZZZ/"
      "XXX...Z.../"
      ".X......../"
      "......GG../"
      ".H.Ht..G../"
      ".HHHt.GGD./"
      ".HtttKGDDW/"
      "....tKKDDW/"
      "....KKJDWW/"
      ".....KJWW./"
      "..mm.JJJ../"
      "QQ.mmJ...f/"
      "QQ..mm...f/"
      ".QQ....fff/"
      ".....F..f./"
      "..FFFF..../"
      "...BF.CCCC/"
      "..BB...CxC/"
      "wwBBB..xxx/"
      ".wwwTTTxxR/"
      "..wN.TRRRR/"
      "...N.T.R../"
      "..NN.T..../"
      "..N....UU./"
      "..NV....U./"
      "...V....UP/"
      "...VVVVUUP/"
      "uuu.....PP/"
      "uyu..zz.PP/"
      "uyy...z.../"
      ".yL...zzz./"
      ".yL..pMMM./"
      ".yL.ppMM../"
      "..L.ppM.../"
      ".LL..pOO../"
      "IIIIIIOO../"
      "......OO.."
     ),
    ),
    (12, 35,
     (
      ".YYYYYJJQQ../"
      "...YJJJQQ.../"
      "......JQQ.../"
      ".X.K....x.../"
      ".XKK...xxx../"
      "XXXKK..xx.../"
      "WX.K..HHH.F./"
      "W....AAHFFFF/"
      "WW..AAHHf..F/"
      ".WW..AAfff../"
      "...t....Tf../"
      "...t....Tf../"
      "...ttt..T.../"
      "...tZZ.TTT../"
      "....Z..nnnn./"
      ".DDDZ.nnNNN./"
      "DDDZZ.NNN.../"
      "UUUU......../"
      "U..U..R.zzz./"
      "GG....RRz.../"
      "G.....Rzz.mm/"
      "GG...RRSSmm./"
      "BG...SSSmm../"
      "BBB..S.CC..M/"
      "BB......C.MM/"
      "...ppppCCMMM/"
      "....pp..C.../"
      ".........y../"
      "uuuww.yyyyy./"
      "uwww.....VVV/"
      "uuwPP......V/"
      ".PPPP....L.V/"
      ".....LLLLL.V/"
      "...OOO....../"
      "...OOOIIIIII"
     ),
     (
      "Y.........QQ/"
      "YJJ......QQQ/"
      "YYJJJK...Qxx/"
      "Y.J.KKKK.xxx/"
      "Y...AAK...xH/"
      ".....AA..HHH/"
      "..X.AA...H.H/"
      ".XXXX......./"
      "..XW.....FF./"
      "t..WW.....FF/"
      "ttt.WWWT..Ff/"
      "tZZ.TTTT..Ff/"
      "tDZ...NT.fff/"
      "DDZ...N...fn/"
      "DDZZ.NN....n/"
      "D....N.....n/"
      ".....N...Rnn/"
      "....UURRRRnz/"
      ".GG.GU.R...z/"
      "..GGGU...zzz/"
      ".BBBUU...z../"
      "..BBS......m/"
      "..BSS.....mm/"
      "...SC.C..mm./"
      "..SSCCCC.m../"
      "uuw........./"
      "uwww..pp.MMM/"
      "uuuwwpppp.MM/"
      ".....y.....M/"
      "....yyyyy.../"
      ".....PPVVVV./"
      "L....PPPP.V./"
      "LLLLL.....V./"
      "OOO...IIIIII/"
      "OOO........."
     ),
    ),
    (14, 30,
     (
      ".....AAX.....Y/"
      "W...AAXXXX.GGY/"
      "W....AAX...GYY/"
      "WWHHH......GGY/"
      ".WWH........GY/"
      "..HH.FF......./"
      "T...FFZZ...K../"
      "TTTT.FZJ.KKKK./"
      "T....FZJJJK.../"
      "D....ZZ.JUUUU./"
      "DD......JU..Ut/"
      "DD.........ttt/"
      "RD.....fff.SSt/"
      "RRRR.mffn...St/"
      "..R..mmfn...SS/"
      "w.....mmn....S/"
      "ww..B..mnn..../"
      "Nww.BBB..nzzz./"
      "Nw..BBx...zC../"
      "NN...xxx.zzCC./"
      "yN....xx...C../"
      "yN.....uuu.CCp/"
      "y......uMu..pp/"
      "yy.....MMu..pp/"
      "y.....MMM....p/"
      "V.QQ......PPPP/"
      "VQQ.OOO...PPL./"
      "VQQ.OOO.LLLLL./"
      "VVV.........../"
      "......IIIIII.."
     ),
     (
      "HHHAA...YYYYY./"
      ".HAA......Y.../"
      ".HHAA...XGG.../"
      ".....FXXXXG.../"
      "W...FFFFXGGK../"
      "WW..F..JJGKKKK/"
      ".WWW....JJJ.Kt/"
      "....T...J....t/"
      ".TTTT......ttt/"
      ".DDDT..f.....t/"
      "..DDDZff..UU../"
      "..ZZZZRfffU.../"
      "..ZRRRR...U.../"
      "....R....SUU../"
      "ww.mm....SSS../"
      ".wwwmm...nnSS./"
      "..wN.mm...nnnn/"
      "...N...xx....C/"
      "..NN...xxx..CC/"
      "..NBB...x....C/"
      "..NBBB..zzz.CC/"
      "..yBuuu...z.../"
      ".yyyyyu...zz../"
      "..QQMuu...pp../"
      ".QQQMM...pppp./"
      ".Q..MMMOOO..../"
      "...V...OOO...P/"
      "...V...L.....P/"
      "...VVVVLLLLLPP/"
      "IIIIII......PP"
     ),
    ),
    (15, 28,
     (
      "yyyyy.ZZ......Y/"
      ".y....Z.....HHY/"
      "...NNNZX....HYY/"
      ".NNNKZZX...HHHY/"
      "..KKKKXXX...WWY/"
      "...KRR.X.....WW/"
      "....R..G.GGx..W/"
      "...RR..GGGxxx.W/"
      ".A.tR......xx../"
      "AAAt.....m...../"
      "A.AtttF..mm..../"
      "...tFFFF..mmC../"
      "...fTTTFww.mCC./"
      "...ffTwww...C../"
      ".fff.TJw....CC./"
      ".....TJSS..zzz./"
      ".....JJJS..z.../"
      "p......JSSzz.nn/"
      "ppQQ.....Snnnn./"
      "ppQQ...DDD.B.../"
      "pQQ...DDD..BB../"
      ".......uu.BBB../"
      "....VVVVu.UUUU./"
      "..M.V.uuu.UOOU./"
      ".MM.V.LLLLLOO../"
      "MMM...LPPPPOO../"
      ".......PP....../"
      "IIIIII........."
     ),
     (
      ".....Z..XYYYYY./"
      "y.ZZZZ.XXXXY.../"
      "yyZ.....XHHH.../"
      "y.......GGH..../"
      "yN.......GHH.../"
      "yNK...R.GGWWW../"
      "NNKK.RR.G...WW./"
      "NKK..tR......W./"
      "N.K..tRRFmm..xx/"
      "....ttttF.mmxxx/"
      ".A.....FF..mmxC/"
      "AAA.....FF...CC/"
      "AfA.......w...C/"
      "fff......wwS.CC/"
      "f...T...wwSS..z/"
      "fTTTT....wS...z/"
      "ppppT....SS.zzz/"
      ".ppQQJJ.....z../"
      "....QQJJJ.....B/"
      "....QQJ...n.BBB/"
      "...DDD...nn..BB/"
      "VVVVDDD..n...UU/"
      "MMMV.....n....U/"
      "MM.V.u...n....U/"
      "M..u.u.......UU/"
      "...uuu.......OO/"
      "IIIIIIL..PPPPOO/"
      "......LLLLLPPOO"
     ),
    ),
    (20, 21,
     (
      "YYYYY..XCC..fff..WWW/"
      ".AYA..XXXC.ff...WW../"
      ".AAA...XCC..f..GWGG./"
      "..A....X.C.....GGG../"
      "..NF.....ZZ..xx..H.H/"
      "..NFFFF..Z...xxx.HHH/"
      "..NNF....Z...px...KH/"
      "...NR...ZZJ..pp.KKKK/"
      "...NRR....J..pp..KSS/"
      "....R...BJJJ.p..SSS./"
      "...RR...BBBJm...S.../"
      ".DDDnnnnBB..mm....zz/"
      "DDDnn.T......mmt..z./"
      "......TTTT....mtzzz./"
      ".UUUU.Tww...Mtttt.../"
      ".U..Uwww...MM.yyyyy./"
      "......w...MMM..y.QQ./"
      "V.PPPP.....OO....QQ./"
      "V.PPuu.....OO...QQL./"
      "V....u.....OO.LLLLL./"
      "VVVuuu......IIIIII.."
     ),
     (
      ".....AA...CC...WW.../"
      "Y...AA....C..fWW..GG/"
      "Y...XAA...CC.fW....G/"
      "YY.XXXX.F.CfffW...GG/"
      "YN..XFFFF..xf..HH.G./"
      "YN.....FZ.xxx...H.../"
      "NN...ZZZZ.xxp..HHH../"
      "NRR..ZJJ...pp..K..../"
      "NDR...BJJJ.pp..KK.../"
      "DDRR.BBJ....p.KK...z/"
      "DDR..BBB.....SSK.zzz/"
      "D.........mm..SSSz../"
      ".....T.nnnnmm...Sz.t/"
      "UUTTTT....nnmm.....t/"
      "U....T...MMM.....ttt/"
      "U.PP....wMM..y.....t/"
      "UUPPPP.wwM...yy.Q..L/"
      ".V....wwuOO..yQQQ..L/"
      ".V....uwuOO..yQQ...L/"
      ".VVVV.uuuOO..y.....L/"
      "......IIIIII......LL"
     ),
    ),
    (20, 21,
     (
      ".....z....tttt..QQUU/"
      "Y..zzz....RRt....QQU/"
      "Y..z...ZZ.FRt..X.QQU/"
      "YY.z....Z.FRR.XXXXUU/"
      "Y.......ZFFR...X..../"
      "YG......ZZFF......../"
      "GGf.K.AA.......WWW../"
      "GffKKKKAA......ppWW./"
      "GGfffKAA......ppppW./"
      "MMM.........DVVV...N/"
      "MM.........DDV.....N/"
      "M..xx....HHDDVJ...NN/"
      ".mmxxx....HD.VJ...Nu/"
      "..mmxC.C.HHH.JJJ.uNu/"
      "...mmCCCC....J...uuu/"
      "y.........LLLLL...../"
      "yy.Bn.....OOwwL...../"
      "yBBBn.T...OO.wwwS.../"
      "y.BBn.TTTTOO..wSS.../"
      "y..nn.TIIIIII..SPP../"
      "...n..........SSPPPP"
     ),
     (
      "YYYYY.zzzt....QQ..../"
      ".GY...zttt...RQQQ.../"
      ".GG.Zzz..t...RR.Q.../"
      "..G.ZZZZ.t...R....../"
      ".GGfffKZ....RRX.UUUU/"
      "..ffKKKK....FXXXUWWU/"
      "...f.K..AAFFFFX...WW/"
      ".........AAppFX....W/"
      "........AApppp.....W/"
      "...mmxxHHDDD....NNN./"
      "..mmxxxHDDD...NNNJJ./"
      ".mm..xHHH......JJJ../"
      "M.....CCCC..V..uuJ../"
      "MM....C.C...V...u.../"
      "MMM......VVVV.uuu.../"
      ".yyyyynnnn.....LLLLL/"
      "..y..nnOOO.....LSSPP/"
      ".....T.OOO..w....SPP/"
      ".B...T......ww...SSP/"
      ".BB..T.......ww...SP/"
      "BBB.TTTIIIIIIw......"
     ),
    ),
]

# Solitaire cycles, indexed by the single unused letter. Each
# line gives two tilings of the same outline. The pair at right
# is rearranged at the left of the next line.
loops = {
    "X": [
        ("BBBAA/BBAA./.B.AA", "xxHHH/xxxH./.x.HH"),
        ("H.H.x./HHHxxx/..Hxx.", "C.C.f./CCCCff/..fff."),
        ("CCCC../C.Cf../..ff../...fff", "UUUU../U.WU../..WW../...WWW"),
        ("UUWWW/UWW../UW.../UU...", "YYYYY/OOY../OO.../OO..."),
        ("...Y./OOOY./OOOYY/...Y./...Y.", "...Z./ZZZZ./Ztttt/...t./...t."),
        ("Z....../ZZZZt../...Zt../....ttt/....t..", "L....../LLLLL../...JJ../....JJJ/....J.."),
        ("J....../JJJ..../.JL..../.JLLLLL", "Q....../QQQ..../.QQ..../.IIIIII"),
        ("Q...../QQQ.../.QQ.../IIIIII", "G...../GGV.../.GV.../GGVVVV"),
        ("VVV../VGG.G/V.GGG/V....", "PPu../PPu.u/P.uuu/P...."),
        ("PPPP./PPuuu/..u../..uu.", "nnnn./zzznn/..z../..zz."),
        ("zz..../.z..../.zzz../.nnnn./....nn", "RR..../.R..../.RRw../.Rwww./....ww"),
        (".R..../RR..ww/.Rwww./.RRw..", ".K..../KK..mm/.KKmm./.Kmm.."),
        ("...K./mKKKK/mmK../.mm../..m..", "...y./yyyyy/MMM../.MM../..M.."),
        ("M...../MM..../MMM.../.yyyyy/..y...", "D...../DD..../DDT.../.DTTTT/..T..."),
        ("TTTDDD/.TDDD./.T..../.T....", "FFpppp/.FFpp./.F..../.F...."),
        ("ppppF../.ppFFFF/...F...", "SSNNN../.SSSNNN/...S..."),
        ("SS.../.SSS./NNNS./..NNN", "AA.../.AAB./AABB./..BBB"),
    ],
    "C": [
        ("A.A../AAA../.AK../.KKKK/...K.", "H.H../HHH../.RH../.RRRR/...R."),
        ("R..HH./RRRRH./..RHHH", "U..Ut./UUUUt./..tttt"),
        ("U..Ut../UUUUt../...tttt", "Z..zz../ZZZZz../...Zzzz"),
        ("z..../zzzZZ/..zZ./..zZ./..ZZ.", "L..../LLLLL/..OO./..OO./..OO."),
        ("LLLLL/LOOO./.OOO.", "Wpppp/WWpp./.WWW."),
        ("W...../WW..../.WWW../..pppp/...pp.", "m...../mm..../.mmB../..mBBB/...BB."),
        ("BBB../.BBmm/.Bmm./.mm..", "TTT../.TMMM/.TMM./.TM.."),
        ("MMM..../.MMT.../..MTTTT/...T...", "DDD..../.DDD.../..yyyyy/...y..."),
        ("DDDyyyyy/.DDDy...", "nnIIIIII/.nnnn..."),
        ("nn...../.nnnn../.IIIIII", "JJ...../.JJJY../.JYYYYY"),
        ("YYYYY/JJY../.JJJ./.J...", "PPuuu/PPu../.Puu./.P..."),
        ("PPu../PPu.u/P.uuu/P....", "VVV../VGG.G/V.GGG/V...."),
        ("V..../V..../VVVV./.GGG./.G.GG", "N..../N..../NNQQ./.NQQ./.N.QQ"),
        ("Q...../QQQ.../.QQNNN/.NNN..", "S...../SSF.../.SFFFF/.SSF.."),
        ("SS..../.SSS../..FS../..FFFF/...F..", "ww..../.www../..wX../..XXXX/...X.."),
        (".X..../XXXX../.Xww../...www/....w.", ".x..../xxxf../.xxf../...fff/....f."),
        (".x.../xxxf./.xxff/.fff.", ".K.../KKAA./.KKAA/.KAA."),
    ],
    "D": [
        ("A.A../AAAmm/.Amm./.mm..", "S.B../SSBBB/.SBB./.SS.."),
        ("B..SS/BBBS./BBSS./..S..", "z..JJ/zJJJ./zzzJ./..z.."),
        ("z..J./zJJJ./zzzJJ/..z..", "U..U./UUUU./YYYYY/..Y.."),
        ("YUUUU/YU..U/YY.../Y..../Y....", "LLLLL/PP..L/PP.../P..../P...."),
        ("LL..../.L..../.L..../.LPPPP/.LPP..", "ZZ..../.Z..../.Z..../.ZZNNN/.NNN.."),
        ("NNN.../..NNNZ/..ZZZZ/..Z...", "VVV.../..VOOO/..VOOO/..V..."),
        ("VVV./VOOO/VOOO/V...", "CCx./Cxxx/CCxx/C..."),
        ("CCCC./C.Cx./..xxx/..xx.", "uuuF./u.uF./..uFF/..FF."),
        ("uu.../u..../uuuF./.FFFF/....F", "GG.../G..../GGQQ./.GQQQ/....Q"),
        ("GG.G./.GGGQ/..QQQ/..QQ.", "WW.p./.WWpp/..Wpp/..Wp."),
        ("WWpppp/.WWpp./..W.../..W...", "IIIIII/.tttt./..t.../..t..."),
        ("IIIIII./...tttt/.....t./.....t.", "yyyyyX./...yXXX/.....X./.....X."),
        (".X...../XXXy.../.Xyyyyy/.X.....", ".K...../KKnn.../.KKnnnn/.K....."),
        (".K...../KKKK.../..Knnnn/..nn...", ".f...../fffT.../..fTTTT/..fT..."),
        ("T..../TTTT./Tfff./...ff/...f.", "M..../MMRR./MMMR./...RR/...R."),
        ("..R../RRRR./R.MMM/..MM./..M..", "..H../HHHw./H.Hww/..ww./..w.."),
        ("HHHw../.Hwww./HH..ww", "AAmm../.AAmm./AA..mm"),
    ],
    "f": [
        ("LLLLL./L..AA./....AA/...AA.", "UUUUF./U..UF./....FF/...FF."),
        ("...FF./UUUUFF/U..UF./....F.", "...ZK./ZZZZKK/Z..KK./....K."),
        ("ZZ..../.Z..K./.ZKKKK/.ZZK..", "RR..../.R..w./.RRwww/.Rww.."),
        ("w....R/wwRRRR/.wwR../.w....", "J....S/JJJSSS/.JSS../.J...."),
        ("SS..../.S..../.SSJ../..SJJJ/..JJ..", "zz..../.z..../.zzz../..PPPP/..PP.."),
        ("zzPPPP/.zPP../.zzz..", "IIIIII/.OOO../.OOO.."),
        ("IIIIII/OOO.../OOO...", "uunnnn/unn.../uuu..."),
        ("nnnn./uu.nn/u..../uuu..", "VGGG./VG.GG/V..../VVV.."),
        ("VVV../VGGG./VG.GG/V....", "pmm../ppmm./pp.mm/p...."),
        ("p..../ppm../ppmm./p..mm/....m", "t..../ttt../tWWW./t..WW/....W"),
        ("t..../ttt../tW.../tWW../..WWW", "B..../BBB../BB.../NNN../..NNN"),
        ("NNN../.BNNN/.BBB./.BB..", "TTT../.TMMM/.TMM./.TM.."),
        ("M..../MM.../MMM.T/.TTTT/....T", "D..../DD.../DDH.H/.DHHH/....H"),
        ("DDD./HDDD/HHH./H.H.", "CCX./CXXX/CCX./C.X."),
        ("CCCCX./.C.CX./...XXX/....X.", "yyyyy./.y.xx./...xxx/....x."),
        ("yyyyy/.yx../.xxx./..xx.", "YYYYY/.QY../.QQQ./..QQ."),
        ("YYYYY/QQY../QQ.../.QQ..", "LLLLL/LAA../AA.../.AA.."),
    ],
    "H": [
        ("A.A../AAAK./.AKK./...KK/...K.", "C.C../CCCC./.fff./...ff/...f."),
        ("CC.../C..../CCfff/Cff../..f..", "UU.../U..../Utttt/UUt../..t.."),
        ("tU..U/tUUUU/ttt../t....", "PP..S/PPSSS/PSS../P...."),
        ("PPS../PPSS./P..S./P..SS", "VVV../Vzzz./V..z./V..zz"),
        ("..V.../zzV.../.zVVVV/.zzz..", "..B.../BBB.../.BBNNN/.NNN.."),
        ("NNN../.BNNN/.BBB./.BB..", "TTT../.TMMM/.TMM./.TM.."),
        ("MMM..../.MMT.../..MTTTT/...T...", "DDD..../.DDD.../..yyyyy/...y..."),
        ("DDDyyyyy/.DDDy...", "nnIIIIII/.nnnn..."),
        ("IIIIII/nnnn../...nn.", "OOOuuu/OOOu../...uu."),
        ("OOuuu/OOu../OOuu.", "LLLLL/Lpp../pppp."),
        ("L...../LLLLL./..pppp/...pp.", "R...../RRRRx./..Rxxx/...xx."),
        (".R.x./RRxxx/.Rxx./.RR..", ".X.w./XXXww/.Xww./.Xw.."),
        ("w...../ww..../.wwX../.wXXXX/...X..", "W...../WW..../.WWW../.YYYYY/...Y.."),
        ("W....../WW...../.WWW.../..YYYYY/....Y..", "m....../mm...../.mmF.../..mFFFF/....F.."),
        ("m..FF/mmFF./.mmF./..mF.", "Q..ZZ/QQQZ./.QQZ./..ZZ."),
        ("Q.ZZ./QQQZ./.QQZ./...ZZ", "G.GG./GGGJ./.JJJ./...JJ"),
        ("G.GG./GGGJJ/.JJJ./...J.", "A.AK./AAAKK/.AKK./...K."),
    ],
    "M": [
        ("L...../LLLLL./...AA./....AA/...AA.", "Z...../ZZZZF./...ZF./....FF/...FF."),
        ("Z..FF./ZZZZFF/...ZF./....F.", "U..UK./UUUUKK/...KK./....K."),
        ("UUK../UKKKK/U..K./UU...", "Cww../CCwww/C..w./CC..."),
        ("ww.../.www./.CwC./.CCCC", "SS.../.SSS./.PPS./.PPPP"),
        ("PPS../PPSS./P..S./P..SS", "VVV../Vzzz./V..z./V..zz"),
        ("..V.../zzV.../.zVVVV/.zzz..", "..B.../BBB.../.BBNNN/.NNN.."),
        ("NNN../BBNNN/BBB../B....", "pJJ../ppJJJ/ppJ../p...."),
        (".ppJJ../ppppJJJ/....J..", ".DDDX../DDDXXXX/....X.."),
        (".X.../XXXX./.XDDD/.DDD.", ".x.../xxxf./.xxff/.fff."),
        (".x.../xxx../xxfff/.ff../..f..", ".W.../mWW../mmWWW/.mm../..m.."),
        ("mm.W.../.mmWW../..mmWWW", "GG.G.../.GGGY../..YYYYY"),
        ("GG.G../.GGG../.YYYYY/...Y..", "QQ.t../.QQt../.QQttt/...t.."),
        ("QQtttt/.QQt../.QQt..", "IIIIII/.OOO../.OOO.."),
        ("IIIIII/OOO.../OOO...", "uunnnn/unn.../uuu..."),
        ("n..../nnuu./.nu../.nuuu/.n...", "R..../RRRR./.TR../.TTTT/.T..."),
        ("TTT.../.T..../.TR.../.TRRRR/....R.", "HHH.../.H..../.HH.../.yyyyy/....y."),
        ("yyyyy/Hy.../HHH../H.H..", "LLLLL/LA.../AAA../A.A.."),
    ],
    "R": [
        ("BBBA./BBAAA/.BA.A", "PPPP./PPGGG/.GG.G"),
        ("G...../GG..../.GPP../GGPPPP", "W...../WW..../.WWW../IIIIII"),
        ("W....../WW...../.WWW.../.IIIIII", "S....../SS...../.Snn.../.SSnnnn"),
        ("S.nn.../SSSnnnn/..SS...", "H.HT.../HHHTTTT/..HT..."),
        ("H.HT./HHHT./..HT./..TTT", "z.ZZ./zzzZ./..zZ./..zZZ"),
        ("z..../zzzZZ/..zZ./..zZ./..ZZ.", "L..../LLLLL/..OO./..OO./..OO."),
        ("LLLLL/LOOO./.OOO.", "yyyyy/DDDy./.DDD."),
        ("DDD..../.DDD.y./..yyyyy", "MMM..../.MMC.C./..MCCCC"),
        ("MCCCC/MMC.C/MMM..", "uUUUU/uUu.U/uuu.."),
        ("UUuuu/.Uu../.Uuu./UU...", "YYYYY/.JY../.JJJ./JJ..."),
        ("JJYYYYY/.JJJY../.J.....", "ttttNNN/.tNNN../.t....."),
        ("NNN.../..NNN./..tttt/....t./....t.", "fff.../..ffX./..fXXX/....X./....X."),
        (".X..../XXXX../.Xfff./....ff/....f.", ".x..../xxxw../.xxww./....ww/....w."),
        ("xx..w./xxxwww/.xww..", "QQ..K./QQKKKK/.QQK.."),
        ("Q..../QQQK./.QQKK/..KK./...K.", "m..../mmFF./.mmFF/..mF./...F."),
        (".F.../mFFFF/mmF../.mm../..m..", ".p.../ppVVV/ppV../.pV../..V.."),
        ("VVVV./Vpppp/V.pp.", "BBAA./BBBAA/B.AA."),
    ],
    "T": [
        ("AApppp/.AApp./AA....", "IIIIII/.nnnn./nn...."),
        ("nnnn...../...nn..../...IIIIII", "VVVV...../...VL..../...VLLLLL"),
        ("LL..../.L..../.LV.../.LV.../.LVVVV", "RR..../.R..../.RR.../.Ry.../.yyyyy"),
        ("R.yyyyy/RRRR.y./..R....", "H.HCCCC/HHHC.C./..H...."),
        ("CHH./CCH./CHHH/CC..", "UUB./UBB./UBBB/UU.."),
        ("BBB.../BBUUUU/.BU..U", "QQZ.../QQZZZZ/.QQ..Z"),
        ("QQ.../QQQ../.ZQ../.ZZZZ/....Z", "PP.../PPz../.Pz../.Pzzz/....z"),
        ("PPPP../PPzzz./....z./....zz", "OOOS../OOOSS./....S./....SS"),
        ("OO.S/OOSS/OOS./.SS.", "GG.J/GJJJ/GGJ./.GJ."),
        ("GGG.../G.GG../..JJ../...JJJ/...J..", "uuu.../u.ut../..ut../...ttt/...t.."),
        ("...t../uuut../..uttt/.uut..", "...F../FFFF../..FNNN/.NNN.."),
        ("N...../N...../NN..../.NF.../.NFFFF/...F..", "W...../W...../WW..../.WW.../.YYYYY/...Y.."),
        ("W...../WW..../.WWW../.YYYYY/...Y..", "w...../ww..../.wwX../.wXXXX/...X.."),
        ("ww..X./.wwwX./..wXXX/....X.", "mm..K./.mmKK./..mmKK/....K."),
        (".K..../KKKKmm/..Kmm./..mm..", ".f..../fffMMM/..fMM./..fM.."),
        ("M..../MM.f./MMMff/.fff.", "D..../DD.x./DDxxx/.Dxx."),
        (".xDDD./xxxDDD/.xx...", ".AApp./AApppp/.AA..."),
    ],
    "w": [
        ("FFAA./.FFAA/.FAA./.F...", "TTTx./.Txxx/.Txx./.T..."),
        (".x...../xxxT.../.xxTTTT/...T...", ".X...../XXXX.../.Xyyyyy/...y..."),
        ("yyyyyX../...yXXXX/.....X..", "IIIIII../...YYYYY/.....Y.."),
        ("IIIIII/YYYYY./..Y...", "QQpppp/QQQpp./..Q..."),
        ("pQQ./ppQQ/ppQQ/p...", "OOO./OOOZ/ZZZZ/Z..."),
        ("ZZ.../.ZOOO/.ZOOO/.ZZ..", "JJ.../.JJJS/.JSSS/.SS.."),
        ("SS...../.SSSJ../...SJJJ/.....J./.....J.", "nn...../.nnnn../...tttt/.....t./.....t."),
        (".nnnn./ttttnn/..t.../..t...", ".fDDD./fffDDD/..f.../..f..."),
        ("D..../DDf../DDf../.Dfff/...f.", "B..../BBB../BBK../.KKKK/...K."),
        ("B..../BBBK./BBKK./...KK/...K.", "M..../MMRR./MMMR./...RR/...R."),
        ("MMMR../MMRRRR/M....R", "VVVV../VLLLLL/V....L"),
        ("V....../V....../VVVV..L/..LLLLL", "z....../z....../zzzU..U/..zUUUU"),
        ("UU.../U..../Uzz../UUz../..zzz", "uu.../u..../uuu../NNN../..NNN"),
        ("uu..../u...../uuuNNN/.NNN..", "GG..../G...../GGPPPP/.GPP.."),
        ("PP../PPPP/GGG./G.GG", "CC../CHHH/CCH./C.HH"),
        ("H..../HHH../HCHC./.CCCC", "W..../Wmm../WWmm./.WWmm"),
        ("m.W.../mmWW../.mmWWW/..m...", "A.A.../AAAF../.AFFFF/..F..."),
    ],
    "x": [
        ("W..../W..../WWAA./.WWAA/..AA.", "V..../V..../VVVV./.pppp/..pp."),
        ("VVVV./Vpppp/V.pp.", "nnnn./GGGnn/G.GG."),
        ("G.GG.../GGGnnnn/..nn...", "H.HT.../HHHTTTT/..HT..."),
        ("TTT../.TH.H/.THHH/.TH..", "ZZu../.Zu.u/.Zuuu/.ZZ.."),
        ("uuu../uZu../uZZZZ/....Z", "OOz../OOz../OOzzz/....z"),
        ("zzz./OOz./OOzz/OO..", "MMM./MMw./Mwww/ww.."),
        ("MMM.../.MMw../..Mww./....ww/....w.", "DDD.../.DDD../..fff./....ff/....f."),
        ("f..../f..../fff../.fDDD/.DDD.", "N..../N..../NNB../.NBBB/.NBB."),
        ("NNN../BBNNN/BBB../B....", "CCX../CXXXX/CCX../C...."),
        ("CC.../C..../CCX../CXXXX/..X..", "UU.../U..../UJJ../UUJJJ/..J.."),
        ("UUUUJ../U..UJJJ/.....J./.....J.", "LLLLL../L..tttt/.....t./.....t."),
        ("tttt..../..tL..../..tLLLLL", "PPPP..../..PP..../..IIIIII"),
        ("IIIIII/PPPP../..PP..", "SYYYYY/SSSY../..SS.."),
        ("Y..../YSS../YYSSS/Y...S/Y....", "y..../yyR../yRRRR/y...R/y...."),
        ("..R.../RRRR../Ryyyyy/....y.", "..Q.../QQQK../QQKKKK/....K."),
        ("Q..../QQQK./.QQKK/..KK./...K.", "m..../mmFF./.mmFF/..mF./...F."),
        ("mm..../.mm.../..mm.F/..FFFF/....F.", "WW..../.WW.../..WA.A/..WAAA/....A."),
    ],
    "y": [
        ("A.A.../AAApp./.Apppp", "W.S.../WWSSS./.WWWSS"),
        ("WSS../WWSSS/.WWWS", "GGG../GUGGU/.UUUU"),
        ("U..U./UUUU./.GGG./.G.GG", "J..F./JJJF./.JFF./.J.FF"),
        ("..F..../FFFFJ../...FJJJ/.....J./.....J.", "..Y..../YYYYY../...tttt/.....t./.....t."),
        ("..Y.../YYYYY./..tttt/...t../...t..", "..X.../XXXXf./..Xfff/...f../...f.."),
        (".X..../XXXX../.Xfff./....ff/....f.", ".x..../xxxw../.xxww./....ww/....w."),
        ("xx..../xxxw../.xwww./....ww", "QQ..../QQmm../.QQmm./....mm"),
        ("m.Q../mmQQQ/.mmQQ/..m..", "C.C../CCCCR/.RRRR/..R.."),
        ("CCCC./CRC../.RRRR/...R.", "PPPP./PPK../.KKKK/...K."),
        ("PPK./PPKK/PKK./P.K.", "DDD./HDDD/HHH./H.H."),
        ("D..../DD.../DDH.H/.DHHH/....H", "M..../MM.../MMM.T/.TTTT/....T"),
        ("TTT../.TMMM/.TMM./.TM..", "NNN../.BNNN/.BBB./.BB.."),
        ("BNNN../BBBNNN/BB....", "VVVV../VLLLLL/VL...."),
        ("V....../V....../VVVV.../..LLLLL/......L", "z....../z....../zzzZ.../..zZZZZ/......Z"),
        ("zZ.../zZZZZ/zzz.Z/..z..", "OO.../OOuuu/OOu.u/..u.."),
        ("OOOuuu/OOOu../...uu.", "IIIIII/nnnn../...nn."),
        ("IIIIII/.nnnn./nn....", "AApppp/.AApp./AA...."),
    ],
}

# Waffles, with the problem number and number of holes.
waffles = [
    (64, 38,
     "....OO...../"
     "....OO.Q.../"
     "....OOIQQQ./"
     "...xx.I.QQ./"
     "..FxxxIDDD./"
     "..F.x.I.DDD/"
     "..FFCCImm../"
     ".FF.C.I.mm./"
     "ppppCCGGGmm/"
     ".pp.C.G.GG./"
     "..nnnnUUUU./"
     ".nn.Y.U.fU./"
     ".MYYYYYff../"
     ".MM.y.X.fff/"
     ".MMMyXXXX../"
     ".AA.y.X.SS./"
     "..AAyySSS../"
     ".AA.y.S.N../"
     ".wzzzTTTN../"
     ".ww.z.T.NN./"
     "..wwzzTZZN./"
     ".Kw.R.T.ZN./"
     "KKKKRRRRZ../"
     "..K.H.R.ZZ./"
     "PPPPHHHWW../"
     "PPJ.H.H.WW./"
     "..JJJttttWu/"
     ".JJ.L.t.uWu/"
     "LLLLLBtVuuu/"
     ".....BBV.../"
     "....BBBVVVV"
    ),
    (65, 26,
     "...........T/"
     "...yyyyyTTTT/"
     "...t.Ky.SS.T/"
     "...tKKKKXSSS/"
     "YttttWKXXXXS/"
     "Y.RR.WW.XH.H/"
     "YYRNNNWWWHHH/"
     "YRRzzNNNDHGG/"
     "Y.Rz.xx.DD.G/"
     "nzzzwxxxDDGG/"
     "nmmwwwxAADGf/"
     "n.mm.ww.AA.f/"
     "nnFmmJZAAfff/"
     "VnFJJJZZZZfI/"
     "V.FF.JJ.BZ.I/"
     "VFFMMMBBBQQI/"
     "VVVMMPPBBQQI/"
     "L.pM.PP.QQ.I/"
     "LppOOOPUUUUI/"
     "LppOOOPUu.U./"
     "L.pC.Cu.u.../"
     "LLCCCCuuu..."
    ),
    (66, 22,
     "...w.SS...../"
     "..wwwISSS.../"
     ".ww..I..SW../"
     "NNN..I..WW../"
     "..NNNIWWW.../"
     "..K..I..f.../"
     ".KK..I..ff../"
     "..KKZZfff.../"
     "..K..Z..RR../"
     "..J..Z..R.../"
     "..JJJZZRR.../"
     ".JJ..X..R.../"
     ".AA..X..x.../"
     "..AAXXXxxx../"
     ".AA..X..xx../"
     "..F..T..GG../"
     ".FFFFTTTTG../"
     ".Fm..T..GG../"
     ".mm..y..G.../"
     "mmyyyyyHHH../"
     "mzz..Y..H.../"
     "..z..Y..HH../"
     "..zzzYYMMM../"
     "..B..Y..MM../"
     ".BB..Y..pM../"
     ".BBBttttpp../"
     "OOO..t..pp../"
     "OOO..t..p.../"
     ".PPPPVVVV.../"
     ".PP..V..QQ../"
     "..L..V..QQ../"
     "..LLLLLQQ.../"
     "uuu..n..C.C./"
     "u.u..n..CCCC/"
     "..uUUnDDD.../"
     "...Unn.DDD../"
     "...Un......./"
     "...UU......."
    ),
    (67, 17,
     "............T./"
     ".....nfffTTTT./"
     ".....n..ff..T./"
     ".....n..fX..t./"
     ".....nnwXXXXt./"
     ".VVVOOnwwXttt./"
     ".V..OO..ww..t./"
     ".V..OO..wK..Y./"
     ".VQQuuuJKKKKY./"
     ".QQQuFuJJJKYY./"
     ".Q..uF..JN..Y./"
     ".R..FF..JN..Y./"
     ".RRRRFFZNNSPP./"
     ".UURZZZZNSSPP./"
     ".U..Zm..NS..P./"
     ".U..mm..SS..P./"
     ".UUmmxxGGGMMM./"
     "HHHmxxxGDGGMM./"
     ".H..Wx..DD..M./"
     "HH..WW..DD..p./"
     ".LLBBWWWADApp./"
     ".LBBBzzzAAApp./"
     ".L..Bz..CA..p./"
     ".L..zz..CC..y./"
     ".LIIIIIICyyyyy/"
     "........CC...."
    ),
]

pieces = table()
if __name__ == "__main__":
    main()
