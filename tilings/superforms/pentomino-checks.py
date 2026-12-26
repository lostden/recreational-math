"""Pentomino checks for Alexandre Muñiz's questions.
Submitted by Manas Agarwal with assistance from OpenAI Codex.

Run this text file with Python 3.10 or newer, without -O. No packages,
files or network access are required. By default, check all the drawings
and then run the three lower bounds and the complete 3:1:1 search.
Pass --figures to check just the drawings.
"""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from functools import reduce
from operator import or_, and_
from sys import argv

names = "FILNPTUVWXYZ"
base = "011/110/010 11111 10/10/10/11 10/10/11/01 11/11/10 111/010/010 101/111 100/100/111 100/110/011 010/111/010 10/11/10/10 110/010/011".split()


def norm(P):
    a, b = map(min, zip(*P))
    return frozenset((x - a, y - b) for x, y in P)


def rot(P):
    R = set()
    for i in range(4):
        P = {(y, -x) for x, y in P}
        R |= {norm(P), norm({(-x, y) for x, y in P})}
    return R


shapes = {
    k: rot(
        {
            (x, y)
            for y, line in enumerate(v.split("/"))
            for x, n in enumerate(line)
            if n == "1"
        }
    )
    for k, v in zip(names, base)
}


def read(w, st):
    assert len(st) == 60
    G = {(i % w, i // w): t for i, t in enumerate(st)}
    for h in names:
        assert norm([p for p in G if G[p] == h]) in shapes[h]
    return G


def check(w, a, colors, b, ratio, proper=True):
    A = read(int(w), a)
    B = read(int(w), b)
    color = dict(zip(names, colors))
    assert Counter(colors) == {k: 3 for k in "ABCD"}
    for (x, y), u in A.items():
        for p in [(x + 1, y), (x, y + 1)]:
            if proper and p in A and u != A[p]:
                assert color[u] != color[A[p]]
    sig = []
    for shape in names:
        vals = Counter(color[A[p]] for p in B if B[p] == shape)
        sig.append("".join(str(vals[c]) for c in "ABCD"))
    assert len(set(sig)) == 12 and set(sig) == {"".join(t) for t in permutations(ratio)}
    return sig


def grid(st):
    return {
        (x, y): int(v)
        for y, row in enumerate(st.strip().split("/"))
        for x, v in enumerate(row)
        if v != "."
    }


def placements(G):
    for t, ways in shapes.items():
        for P in ways:
            i, j = min(P)
            for x, y in G:
                V = frozenset((a + x - i, b + y - j) for a, b in P)
                if V <= G.keys():
                    yield t, V


def verify(st, mode, verbose=True):
    G = grid(st)
    ncolors = {"pan": 5, "two": 3, "221": 4}[mode]
    assert set(G.values()) == set(range(ncolors))
    good = {}
    sigs = set()
    count = 0
    for t, P in placements(G):
        count += 1
        occ = Counter(G[p] for p in P)
        d = "".join(str(z) for z in sorted(occ.values(), reverse=True))
        if mode == "pan":
            valid = d == "11111"
        elif mode == "two":
            valid = d in ("32", "41") and max(occ) < 3
        else:
            valid = d == mode and max(occ) < 4
        if valid:
            sig = "".join(
                str(occ[i])
                for i in range(5 if mode == "pan" else 3 if mode == "two" else 4)
            )
            assert t not in good and (mode == "pan" or sig not in sigs), (t, sig, P)
            sigs.add(sig)
            good[t] = P, sig
    assert set(good) == set(names)
    assert set.union(*(set(P) for P, s in good.values())) == set(G)
    if verbose:
        print(mode, len(G), st, count, "placements", [(k, good[k][1]) for k in names])
    return good


def perimeter_edges(T):
    out = set()
    for x, y in T:
        for a, b in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            q = (x + a, y + b)
            if q not in T:
                out.add(frozenset({(x, y), q}))
    return frozenset(out)


def possible_edges(G):
    families = [[perimeter_edges(P) for P in row] for row in G.values()]

    def try_it(rows):
        # Each of the twelve shapes must appear. Any grid edges common
        # to all remaining placements of any one shape are compulsory.
        while True:
            forced = reduce(or_, (reduce(and_, family) for family in rows))
            if any(sum(path <= forced for path in group) > 1 for group in families):
                return False
            next_rows = []
            for row in rows:
                options = [
                    path
                    for path in row
                    if not any(
                        sum(x <= forced | path for x in group) > 1 for group in families
                    )
                ]
                if not options:
                    return False
                next_rows.append(options)
            if rows == next_rows:
                break
            rows = next_rows
        sizes = [(len(t), i) for i, t in enumerate(rows) if len(t) > 1]
        if not sizes:
            return True
        _, i = min(sizes)
        return any(try_it(rows[:i] + [[path]] + rows[i + 1 :]) for path in rows[i])

    return try_it(families)


def possible_colors(F, G):
    groups = list(G.values())
    weights = Counter(q for group in groups for T in group for q in T)
    for chosen in G["X"]:
        # The colors on a valid X can be prescribed by permuting their names.
        values = {p: i for i, p in enumerate(sorted(chosen))}
        order = sorted(F - chosen, key=lambda x: -weights[x])

        def fill(i):
            for group in groups:
                left = done = 0
                for T in group:
                    seen = 0
                    for cell in T:
                        if cell not in values:
                            continue
                        bit = 1 << values[cell]
                        if seen & bit:
                            break
                        seen |= bit
                    else:
                        left += 1
                        if seen == 31:
                            done += 1
                if left == 0 or done > 1:
                    return False
            if i == len(order):
                return True
            p = order[i]
            for c in range(5):
                values[p] = c
                if fill(i + 1):
                    return True
            del values[p]
            return False

        if fill(0):
            return True
    return False


def list_placements(S):
    G = {}
    for tag in "XIVUTPZYWNLF":
        choices = []
        for P in shapes[tag]:
            i, j = min(P)
            for x, y in S:
                # Quickly reject failed translations.
                if all((x - i + a, y - j + b) in S for a, b in P):
                    choices.append(frozenset((x - i + a, y - j + b) for a, b in P))
        if not choices:
            return None
        G[tag] = choices
    return G


def smaller_boards():
    level = {frozenset((x, 0) for x in range(5))}
    for n in range(5, 12):
        covered = 0
        for S in level:
            G = list_placements(S)
            if G is None:
                continue
            covered += 1
            assert not possible_edges(G)
            assert not possible_colors(S, G)
        print("size, rooted sets, complete covers", n, len(level), covered, flush=True)
        if n == 11:
            break
        level = {
            S | {p}
            for S in level
            for x, y in S
            for p in [(x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)]
            if p not in S
        }


def adj(u):
    x, y = u
    return {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}


def links(P):
    return frozenset(frozenset((u, v)) for u in P for v in adj(u) & P)


def squares(P):
    # The only pentomino with an interior grid vertex is P.
    return {(x + 1, y + 1) for x, y in P if {(x + 1, y), (x, y + 1), (x + 1, y + 1)} <= P}


def open_witness():
    G = grid("000..0./000.000/0....0./0....../0......")
    E = links(G.keys()) - {frozenset({(0, 0), (1, 0)})}
    vertex = {(2, 1)}
    good = {}
    for t, P in placements(G):
        if links(P) <= E and squares(P) <= vertex:
            assert t not in good
            good[t] = P
    assert set(good) == set(names)
    assert len(G) == 14 and set().union(*good.values()) == G.keys()
    return G, E, vertex, good


def open_lower():
    # Every orientation is translated so that (0,0) lies in it.
    # Only placements through the newest cell can add a repeated tree.
    patterns = []
    for t, family in shapes.items():
        if t == "P":
            continue
        for T in family:
            for a, b in T:
                P = frozenset((x - a, y - b) for x, y in T)
                patterns.append((t, P, links(P)))

    def grow(layer):
        next_level = {}
        for E, (S, known) in layer.items():
            for a, b in set().union(*(adj(u) for u in S)) - S:
                p = (a, b)
                hits = list(adj(p) & S)
                for size in range(1, len(hits) + 1):
                    for used in combinations(hits, size):
                        F = E | {frozenset((p, q)) for q in used}
                        V = S | {p}

                        # Put the lexicographically first cell at (0,0).
                        def translate(G, i, j):
                            return frozenset((x - i, y - j) for x, y in G)

                        x0, y0 = min(V)
                        key = frozenset(translate(segment, x0, y0) for segment in F)
                        if key in next_level:
                            continue
                        rel = translate(V, a, b)
                        marks = known.copy()
                        for t, T, L in patterns:
                            if not T <= rel:
                                continue
                            if all(translate(e, -a, -b) in F for e in L):
                                if t in marks:
                                    break
                                marks.add(t)
                        else:
                            next_level[key] = translate(V, x0, y0), marks
        return next_level

    # Disconnected case. At most one P can be gained over all components.
    level = {frozenset(): (frozenset({(0, 0)}), set())}
    most = {}
    for n in range(2, 9):
        level = grow(level)
        if n >= 5:
            most[n] = max(len(M) for V, M in level.values())
            print("open components", n, len(level), most[n])
    for i in range(5, 9):
        for j in range(5, 14 - i):
            assert most[i] + most[j] + 1 < 12
    # Connected case. Start with the four indispensable edges of X.
    cross = next(iter(shapes["X"]))
    level = {links(cross): (cross, {"X"})}
    for n in range(6, 14):
        level = grow(level)
        print("contains X", n, len(level))
        for E, (V, M) in level.items():
            if len(M) != 11:
                continue
            # Each P needs one specific interior vertex. For each choice
            # of such a vertex, it must enable exactly one placement.
            tally = Counter()
            for t, T in placements(dict.fromkeys(V)):
                if t == "P" and links(T) <= E:
                    tally.update(squares(T))
            assert 1 not in tally.values()


def enumerate_tilings(w):
    h = 60 // w
    # The 72 constraints are 60 cells and 12 names.
    index = [0] * 72
    tiles = []
    for i, t in enumerate(names):
        for P in shapes[t]:
            a, b = map(max, zip(*P))
            for x, y in product(range(w - a), range(h - b)):
                entries = [(y + j) * w + x + k for k, j in P] + [60 + i]
                row = 1 << len(tiles)
                for z in entries:
                    index[z] |= row
                tiles.append((entries, sum(1 << u for u in entries[:5]), i))
    conflict = [0] * len(tiles)
    for r, (cols, mask, kind) in enumerate(tiles):
        for z in cols:
            conflict[r] |= index[z]
    result = []
    placed = [0] * 12
    full = (1 << 60) - 1

    def visit(rows, vacant, remaining):
        if not remaining:
            result.append(tuple(placed))
            return
        low = 1 << 30
        scan = remaining
        while scan:
            bit = scan & -scan
            m = rows & index[59 + bit.bit_length()]
            n = m.bit_count()
            if n == 0:
                return
            if n < low:
                low = n
                choices = m
            scan -= bit
        scan = vacant
        # Top and bottom unfilled cells, and their neighbors, are often restrictive.
        while scan:
            bit = scan & -scan
            m = rows & index[bit.bit_length() - 1]
            n = m.bit_count()
            if n == 0:
                return
            if n < low:
                low = n
                choices = m
            scan -= bit
            if low == 1:
                break
        while choices:
            bit = choices & -choices
            choices -= bit
            r = bit.bit_length() - 1
            _, mask, j = tiles[r]
            placed[j] = mask
            visit(rows & ~conflict[r], vacant ^ mask, remaining ^ (1 << j))

    visit((1 << len(tiles)) - 1, full, (1 << 12) - 1)
    return result


def possibilities(tilings):
    # To see 3,1,1,0, a five-cell target must touch at least two
    # one-cell portions of source pieces. Tabulate possible sources.
    where = defaultdict(int)
    for i, T in enumerate(tilings):
        for P in T:
            where[P] |= 1 << i
    ok = {}
    for P in where:
        bad = large = 0
        for Q, loc in where.items():
            shared = (P & Q).bit_count()
            if shared >= 4:
                bad |= loc
            if shared >= 2:
                bad |= large & loc
                large |= loc
        ok[P] = ((1 << len(tilings)) - 1) & ~bad

    def allowed(t):
        may = (1 << len(tilings)) - 1
        for P in t:
            may &= ok[P]
            if not may:
                break
        return may

    for i, T in enumerate(tilings):
        m = allowed(T)
        while m:
            b = m & -m
            m -= b
            yield b.bit_length() - 1, i


def coloring(A, B, w, proper):
    # Each color is used on exactly three pentominoes.
    edge = sum(1 << (i * w) for i in range(60 // w))

    def near(P):
        return ((P << 1) & ~edge) | ((P & ~edge) >> 1) | (P >> w) | (P << w)

    triples = {}
    for a, b, c in combinations(range(12), 3):
        if proper and (near(A[a]) & (A[b] | A[c]) or near(A[b]) & A[c]):
            continue
        footprint = A[a] | A[b] | A[c]
        # Each color occurs 0, 1 or 3 times per piece. Its 12 counts
        # must contain three zeros, six ones, and three threes.
        vals = [(P & footprint).bit_count() for P in B]
        if vals.count(0) != 3 or vals.count(1) != 6 or vals.count(3) != 3:
            continue
        triples[(1 << a) | (1 << b) | (1 << c)] = vals

    def assign(left, decided):
        if not left:
            columns = list(zip(*(triples[i] for i in decided)))
            valid = len(set(columns)) == 12 and all(
                sorted(z) == [0, 1, 1, 3] for z in columns
            )
            return valid
        first = left & -left
        return any(
            assign(left ^ m, decided + [m]) for m in triples if first & m and m & left == m
        )

    return assign(4095, [])


def summary(w, T):
    pairs = list(possibilities(T))
    both = {(p, q) for p, q in pairs if p < q and (q, p) in pairs}
    prop = {(p, q) for p, q in pairs if coloring(T[p], T[q], w, True)}
    loose = {(p, q) for p, q in pairs if coloring(T[p], T[q], w, False)}
    print(
        w,
        len(T),
        len(pairs),
        len(both),
        len(prop),
        len(loose),
        sum(1 for p, q in both if (p, q) in loose and (q, p) in loose),
        flush=True,
    )
    assert not any((p, q) in prop and (q, p) in prop for p, q in both)
    return prop, loose


def outline_check():
    # Each drawn unit edge separates the two cells specified below.
    # Search the whole bounding rectangle, even its blank cells.
    edges = {
        frozenset(pair)
        for pair in [
            [(-1, 2), (0, 2)],
            [(0, 1), (0, 2)],
            [(0, 2), (0, 3)],
            [(0, 2), (1, 2)],
            [(1, 0), (2, 0)],
            [(1, 1), (1, 2)],
            [(1, 2), (1, 3)],
            [(1, 2), (2, 2)],
            [(2, -1), (2, 0)],
            [(2, 0), (2, 1)],
            [(2, 0), (3, 0)],
            [(2, 1), (2, 2)],
            [(2, 1), (3, 1)],
            [(2, 2), (2, 3)],
            [(2, 2), (3, 2)],
            [(2, 3), (3, 3)],
            [(3, -1), (3, 0)],
            [(3, 0), (3, 1)],
            [(3, 0), (4, 0)],
            [(3, 1), (3, 2)],
            [(3, 1), (4, 1)],
            [(3, 2), (3, 3)],
            [(3, 2), (4, 2)],
            [(3, 3), (3, 4)],
            [(3, 4), (4, 4)],
            [(4, 1), (4, 2)],
            [(4, 2), (4, 3)],
            [(4, 2), (5, 2)],
            [(4, 3), (5, 3)],
            [(4, 4), (4, 5)],
            [(4, 4), (5, 4)],
            [(5, 2), (5, 3)],
            [(5, 3), (5, 4)],
            [(5, 3), (6, 3)],
        ]
    }
    board = {p for p in product(range(6), range(5))}
    cells = grid("..00../...0../00000./...000/....0.")
    used = {}
    for t, T in placements(dict.fromkeys(board)):
        if perimeter_edges(T) <= edges:
            assert t not in used
            used[t] = T
    assert set(used) == set(names)
    assert set().union(*used.values()) == cells.keys() and len(cells) == 12
    assert set().union(*(perimeter_edges(T) for T in used.values())) == edges
    print("perimeters", len(edges), "unit edges, 12 cells, 12 outlines")


def figures():
    # The 60-letter strings give ten rows of six. In the note both
    # rectangles are transposed. The colors are in FILNPTUVWXYZ order.
    pairs = [
        [
            "6",
            "2210",
            "IIIIIZLPPZZZLPPZNNLPNNNTLLXTTTWXXXFTWWXFFFVWWFUUVYYYYUVVVYUU",
            "ACDABBDABCCD",
            "UUYVVVUYYYYVUUFWWVFFFXWWTFXXXWTTTXLLTNNNPLNNZPPLZZZPPLZIIIII",
            "2210",
            "ACDABBDABCCD",
        ],
        [
            "6",
            "3200",
            "FFYYYYIFFYZVIFZZZVITZVVVITTTUUITNNNULNNXUULWXXXPLWWXPPLLWWPP",
            "DCDBBACBADAC",
            "PPWWLLPPXWWLPXXXWLUUXNNLUNNNTIUUTTTIVVVZTIVZZZFIVZYFFIYYYYFF",
            "3200",
            "DCDBBACBADAC",
        ],
        [
            "6",
            "4100",
            "IFLLLLIFFFXLITFXXXITTTXWITNNWWNNNWWZPPVZZZPPVZUUPYVVVUYYYYUU",
            "ACDADBCBBCAD",
            "LLXVVVLXXXPVLFXPPVLFFPPZFFTZZZTTTZWWUUTWWYUNNWYYUUNNNYIIIIIY",
            "4100",
            "ACBACBDACDBD",
        ],
        [
            "6",
            "3110",
            "FFTTTYLFFTYYLFXTNYLXXXNYLLXWNNUUWWPNUWWVPPUUZVPPZZZVVVZIIIII",
            "BAABDDDBACCC",
            "PPPXUUPPXXXUNWWXUUNNWWLLINTWYLINTYYLITTTYLIZZFYVIZFFFVZZFVVV",
        ],
        [
            "6",
            "3110",
            "LLLLFNLXFFFNXXXFNNTXWWNITTTWWITPPPWIYPPZZIYUUVZIYYUVZZYUUVVV",
            "ABBCABCADCDD",
            "VVVUUYZZVUYYIZVUUYIZZPPYIWPPPTIWWTTTINWWXTNNFXXXNFFFXLNFLLLL",
            "3110",
            "ABBCABCADCDD",
        ],
    ]
    for i, (w, t, a, c, b, *r) in enumerate(pairs):
        print(t, "A to B", check(w, a, c, b, t, i < 4))
        if r:
            print(t, "B to A", check(w, b, r[1], a, r[0], i < 4))
    verify("10.../12340/042../1.1..", "pan")
    verify(".3.../13.../21.2./.0231/.0.3././112/2../3..", "221")

    outline_check()
    open_witness()
    print("open pentominoes, 14 cells, all 12 unique")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    figures()
    if "--figures" not in argv:
        open_lower()
        smaller_boards()
        print("width tilings candidates both proper loose loose-both")
        for w in range(3, 7):
            summary(w, enumerate_tilings(w))
    print("All requested checks passed.")
