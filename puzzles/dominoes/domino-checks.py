"""Checks for Michael Keller's domino construction questions.
Submitted by Manas Agarwal with help from OpenAI Codex.

Run with Python 3.10 or newer, with assertions on. No other files,
third-party libraries, network access or special options are needed.
The input to the uniqueness test is just the grid of numbers.
"""

from itertools import combinations, product
from itertools import combinations_with_replacement
from math import prod
from collections import Counter


# The data are printed exactly as in the diagrams, row by row.
# A, B and C denote 10, 11 and 12 for the double-twelve set.
def check(name, rows, expected):
    H = len(rows)
    W = len(rows[0])
    board = {(x, y): int(v, 16) for y, s in enumerate(rows) for x, v in enumerate(s)}
    n = max(board.values())
    assert W == n + 1 and H == n + 2 and len(board) == W * H
    assert all(len(r) == W for r in rows)
    kinds = list(combinations_with_replacement(range(n + 1), 2))
    columns = {("pair", p): set() for p in kinds}
    columns.update({("cell", p): set() for p in board})
    pieces = {}
    freq = Counter()
    for x, y in board:
        u = (x, y)
        for v in ((x + 1, y), (x, y + 1)):
            if v in board:
                kind = tuple(sorted((board[u], board[v])))
                freq[kind] += 1
                row = (("cell", u), ("cell", v), ("pair", kind))
                pieces[u, v] = row
                for column in row:
                    columns[column].add((u, v))
    assert [freq[p] for p in kinds] == expected
    assert sum(freq.values()) == 2 * W * H - W - H
    # Algorithm X, with a dictionary of sets. Remove the three constraints
    # met by a proposed placement and then restore them before the next one.
    answer = []
    trail = []

    def visit():
        if not columns:
            answer.append(tuple(sorted(trail)))
            return
        col = min(columns, key=lambda j: len(columns[j]))
        for edge in tuple(columns[col]):
            trail.append(edge)
            removed = []
            for c in pieces[edge]:
                for other in columns[c]:
                    for d in pieces[other]:
                        if d != c:
                            columns[d].remove(other)
                removed.append((c, columns.pop(c)))
            visit()
            for c, links in reversed(removed):
                columns[c] = links
                for other in links:
                    for d in pieces[other]:
                        if c != d:
                            columns[d].add(other)
            trail.pop()
            if len(answer) >= 2:
                break

    visit()
    assert len(answer) == 1
    one = sum(v == 1 for v in freq.values())
    mixed = sum(v == 1 and a != b for (a, b), v in freq.items())
    diag = sorted((freq[i, i] for i in range(n + 1)), reverse=True)
    off = sorted((freq[i, j] for i, j in kinds if i != j), reverse=True)
    print(
        name,
        "single occurrences",
        one,
        "non-doubles",
        mixed,
        "largest doubles",
        diag[:4],
        "largest non-doubles",
        off[:3],
        "product",
        prod(freq.values()),
        flush=True,
    )
    return answer[0]


def neighbors(p):
    x, y = p
    return {(x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)}


def exterior(T, S):
    # Every cell of T must have a distinct adjacent partner outside S.
    # Allow cells even beyond the board for this necessary test.
    if not T:
        return True
    p = min(T, key=lambda u: len(neighbors(u) - S))
    return any(exterior(T - {p}, S | {q}) for q in neighbors(p) - S)


def at21():
    # Up to a turn, the bounding boxes have one of these three sizes.
    choices = []
    for w, h in ((3, 6), (4, 4), (4, 5)):
        board = set(product(range(w), range(h)))
        for holes in combinations(board, w * h - 16):
            S = board - set(holes)
            if len({x for x, y in S}) < w or len({y for x, y in S}) < h:
                continue
            edges = [(u, v) for u in S for v in (neighbors(u) & S) if u < v]
            if len(edges) < 23:
                continue
            vertices = sorted(S)
            for lower in combinations(vertices[1:], 7):
                A = set(lower) | {vertices[0]}
                if sum((u in A) != (v in A) for u, v in edges) != 21:
                    continue
                for x, y in edges:
                    if x not in A or y not in A:
                        continue
                    for a, b in edges:
                        if a in A or b in A:
                            continue
                        for c, d in edges:
                            if (c in A) == (d in A):
                                continue
                            R = {a, b, c, d, x, y}
                            if len(R) != 6 or not exterior(S - R, S):
                                continue
                            choices.append((S, A, R))
    return choices


def embeds():
    all_boards = set(product(range(7), range(8)))
    usable = {}
    entries = at21()
    for S, A, R in entries:
        for swap in [False, True]:

            def orient(p):
                x, y = p
                return (y, x) if swap else (x, y)

            w, h = map(max, zip(*map(orient, S)))
            for i, j in product(range(7 - w), range(8 - h)):

                def place(group):
                    return frozenset((i + x, j + y) for x, y in map(orient, group))

                U, T, B = map(place, [S, R, A])
                if all(neighbors(p) & (all_boards - U) for p in U - T):
                    # Fix the two digit names by putting the first point in B.
                    usable.setdefault(U, set()).add((T, B if min(U) in B else U - B))
    good = 0
    for U, V in combinations(usable, 2):
        if U & V:
            continue
        contacts = [(a, b) for a in U for b in neighbors(a) & V]
        if len(contacts) < 4:
            continue
        good += 1
        for R, A in usable[U]:
            for T, B in usable[V]:
                kinds = {
                    (a in A, b in B) for a, b in contacts if a not in R and b not in T
                }
                assert len(kinds) < 4
    assert (len(entries), len(usable), good) == (10, 112, 14)
    print(
        "21-contact layouts, eligible positions, close pairs",
        len(entries),
        len(usable),
        good,
    )


def packs(w, h, e):
    S = set()
    for a in range(1, 17 - e):
        for b in range(1, 17 - e - a):
            if a * b < 8:
                continue
            for G in combinations(product(range(a), range(b)), 8):
                if sum(len(neighbors(p) & set(G)) for p in G) != 2 * e:
                    continue
                for i, j in product(range(w - a + 1), range(h - b + 1)):
                    S.add(frozenset((x + i, y + j) for x, y in G))
    return sorted(S, key=sorted)


def allfour():
    P = packs(7, 8, 10)
    Q = packs(7, 8, 9)

    def ring(T):
        return set().union(*(neighbors(p) for p in T)) - T

    R = list(map(ring, P))
    edges = {
        i: {
            j
            for j in range(i + 1, len(P))
            if P[i].isdisjoint(P[j]) and not R[i].isdisjoint(P[j])
        }
        for i in range(len(P))
    }
    other = {
        i: {k for k, T in enumerate(Q) if T.isdisjoint(P[i]) and not T.isdisjoint(R[i])}
        for i in range(len(P))
    }
    print(len(P), len(Q))
    triples = 0
    assert len(P) == 178 and len(Q) == 3273
    for i in edges:
        for j in edges[i]:
            s = other[i] & other[j]
            for k in edges[i] & edges[j]:
                triples += 1
                assert not (edges[i] & edges[j] & edges[k])
                for l in s & other[k]:
                    yield P[i], P[j], P[k], Q[l]

    print("three mutually touching groups", triples)
    assert triples == 7862


# The second list in each entry gives the expected frequencies in order
# 00, 01, ..., 0n, 11, 12, ..., nn. The program recomputes them all.
boards = {
    "A": (
        [
            "1054545",
            "2321645",
            "4616450",
            "6121645",
            "6123230",
            "4612323",
            "6123030",
            "0503054",
        ],
        [
            1, 1, 1, 10, 1, 8, 1,
            1, 11, 1, 1, 1, 13,
            1, 14, 1, 1, 1,
            1, 1, 1, 1,
            1, 10, 10,
            1, 1,
            1,
        ],
    ),
    "B": (
        [
            "1133336",
            "1233334",
            "2150552",
            "1205001",
            "2410550",
            "4610505",
            "6424466",
            "6422646",
        ],
        [
            2, 5, 1, 1, 1, 18, 1,
            3, 11, 1, 1, 1, 1,
            2, 1, 8, 1, 1,
            10, 1, 3, 1,
            2, 1, 12,
            3, 1,
            3,
        ],
    ),
    "C": (
        [
            "5333645",
            "1333464",
            "1335564",
            "2200046",
            "2200064",
            "2250056",
            "2245111",
            "6564111",
        ],
        [
            10, 1, 2, 1, 1, 6, 1,
            8, 1, 2, 1, 3, 1,
            10, 1, 1, 2, 1,
            10, 1, 3, 1,
            1, 6, 15,
            1, 5,
            1,
        ],
    ),
    "D": (
        [
            "6323326",
            "5232234",
            "2323326",
            "4510104",
            "5401015",
            "4510104",
            "6510654",
            "5601466",
        ],
        [
            1, 21, 1, 1, 3, 1, 2,
            1, 1, 1, 1, 4, 1,
            1, 20, 1, 2, 2,
            2, 1, 1, 1,
            1, 10, 7,
            1, 7,
            1,
        ],
    ),
    "E": (
        [
            "6445401",
            "4554510",
            "5245401",
            "2310101",
            "3201010",
            "4532366",
            "5223266",
            "6332366",
        ],
        [
            1, 20, 1, 2, 2, 1, 1,
            1, 1, 1, 2, 1, 1,
            1, 18, 1, 6, 1,
            1, 1, 1, 3,
            1, 17, 2,
            1, 1,
            7,
        ],
    ),
    "F": (
        [
            "3729996356",
            "6458400096",
            "7886200008",
            "1444100006",
            "1336845792",
            "2284313112",
            "3692975115",
            "8579647485",
            "3128537491",
            "8761962325",
            "5787534927",
        ],
        [
            15, 1, 1, 1, 2, 1, 2, 1, 1, 4,
            5, 4, 5, 4, 5, 1, 5, 3, 3,
            3, 4, 3, 3, 5, 4, 2, 7,
            1, 6, 5, 6, 2, 5, 2,
            3, 2, 5, 5, 7, 3,
            1, 3, 7, 6, 3,
            1, 2, 6, 6,
            2, 4, 4,
            1, 4,
            2,
        ],
    ),
    "G": (
        [
            "4388243287",
            "4019979966",
            "2108824655",
            "2013742334",
            "4100102465",
            "9011018477",
            "9450106692",
            "9771016945",
            "5336757885",
            "3787683526",
            "8655392392",
        ],
        [
            1, 30, 2, 2, 3, 1, 1, 1, 1, 1,
            1, 1, 1, 1, 2, 2, 2, 2, 1,
            2, 4, 8, 2, 2, 2, 5, 6,
            2, 4, 6, 4, 6, 5, 3,
            2, 4, 3, 4, 2, 5,
            3, 6, 5, 4, 1,
            3, 8, 4, 5,
            2, 5, 4,
            3, 5,
            4,
        ],
    ),
    "H": (
        [
            "4332166508",
            "9922409335",
            "1666724515",
            "9007992549",
            "6328825564",
            "7369827007",
            "1185837012",
            "8390044817",
            "7735204599",
            "5744838110",
            "6126867143",
        ],
        [
            4, 3, 4, 4, 4, 4, 4, 4, 3, 4,
            4, 3, 3, 4, 3, 3, 4, 4, 4,
            3, 4, 4, 4, 4, 4, 4, 4,
            3, 4, 4, 3, 4, 4, 4,
            3, 4, 3, 4, 3, 4,
            4, 3, 3, 4, 3,
            3, 4, 3, 4,
            3, 3, 3,
            4, 4,
            3,
        ],
    ),
    "I": (
        [
            "3168228761",
            "4313882676",
            "8340929829",
            "3109282992",
            "5010439001",
            "7675042543",
            "6754434057",
            "7575010945",
            "4576892831",
            "0767928316",
            "9545831616",
        ],
        [
            1, 8, 1, 1, 11, 7, 1, 1, 1, 10,
            1, 1, 12, 1, 1, 9, 1, 1, 1,
            1, 1, 3, 1, 1, 1, 14, 16,
            1, 10, 1, 1, 1, 9, 1,
            1, 10, 1, 1, 1, 1,
            1, 1, 15, 1, 1,
            1, 16, 3, 1,
            1, 1, 1,
            1, 7,
            1,
        ],
    ),
    "J": (
        [
            "1305666825",
            "4016676588",
            "2307976582",
            "8019714142",
            "2403941428",
            "2403301779",
            "0143937993",
            "0109799328",
            "4417933042",
            "1285565658",
            "7858556762",
        ],
        [
            2, 11, 1, 11, 9, 1, 1, 1, 1, 1,
            2, 1, 1, 14, 1, 1, 6, 1, 1,
            2, 2, 9, 1, 1, 1, 14, 1,
            4, 1, 1, 1, 1, 1, 15,
            2, 1, 1, 1, 1, 1,
            4, 12, 1, 11, 1,
            6, 8, 1, 1,
            2, 1, 17,
            2, 1,
            2,
        ],
    ),
    "K": (
        [
            "4976126A9B1C9",
            "71741789715CC",
            "2A5A2B2624155",
            "3A8A798A53199",
            "8A263B436BC3B",
            "6BC572529AC64",
            "675A5218C3914",
            "4BB4787A70C85",
            "3884A62350006",
            "B63C2CC13000B",
            "144599CB40009",
            "3BBB984270000",
            "3C7A13316128A",
            "88847A5C69625",
        ],
        [
            19, 1, 1, 2, 1, 1, 1, 2, 2, 2, 1, 1, 2,
            2, 5, 6, 5, 5, 4, 6, 2, 5, 2, 4, 4,
            1, 3, 2, 5, 7, 7, 7, 2, 4, 4, 4,
            2, 6, 4, 4, 2, 5, 2, 5, 5, 4,
            3, 3, 4, 5, 4, 1, 4, 7, 2,
            1, 3, 6, 2, 3, 8, 2, 7,
            2, 3, 4, 4, 4, 4, 3,
            1, 4, 4, 6, 4, 2,
            3, 4, 6, 2, 3,
            3, 3, 6, 7,
            3, 3, 1,
            3, 4,
            5,
        ],
    ),
    "L": (
        [
            "B6847C5993B64",
            "9374569323853",
            "CA4BBA964B228",
            "C0101AC338CA8",
            "C101001A82A59",
            "50101108726B4",
            "42646015327B2",
            "94872109586CA",
            "983A7019A6B57",
            "7C957105C23A7",
            "237B301888296",
            "4AC7310C924A6",
            "7A5BBBAB56C44",
            "3559C668C42B7",
        ],
        [
            1, 39, 1, 1, 1, 2, 1, 1, 1, 1, 3, 1, 2,
            1, 1, 1, 1, 1, 2, 1, 1, 1, 2, 2, 2,
            3, 6, 8, 1, 5, 5, 8, 3, 3, 3, 3,
            3, 2, 4, 3, 6, 6, 5, 5, 5, 2,
            2, 2, 6, 6, 3, 3, 4, 5, 3,
            2, 3, 3, 4, 9, 7, 6, 6,
            2, 3, 5, 3, 5, 6, 4,
            2, 4, 2, 5, 5, 4,
            3, 3, 3, 3, 5,
            4, 4, 2, 5,
            2, 3, 7,
            4, 3,
            2,
        ],
    ),
    "M": (
        [
            "BAB2205B53B86",
            "25A0B6676B4C6",
            "3888B4226B154",
            "054244A910A36",
            "2581544740ACA",
            "AA257822C1281",
            "132C7A9711B80",
            "98650CC627538",
            "9607BB3339555",
            "334095911B06A",
            "C430316CCC994",
            "892C74AC07A80",
            "749BA18617A90",
            "BC9961778C373",
        ],
        [
            3, 4, 3, 4, 4, 4, 4, 4, 4, 3, 3, 4, 4,
            4, 3, 4, 4, 4, 4, 4, 4, 3, 4, 3, 4,
            4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 3,
            3, 4, 4, 3, 3, 4, 4, 3, 3, 4,
            4, 4, 3, 4, 3, 4, 4, 4, 4,
            4, 4, 4, 4, 3, 4, 4, 3,
            3, 4, 4, 4, 4, 3, 4,
            3, 4, 4, 4, 3, 4,
            3, 4, 4, 3, 4,
            4, 4, 4, 3,
            3, 4, 4,
            3, 4,
            4,
        ],
    ),
    "N": (
        [
            "2070BABAB5691",
            "3717141965696",
            "01B714A356569",
            "541BB13965628",
            "9397A4269703C",
            "6C30C8C824569",
            "58058C8C32097",
            "BA5658CA32479",
            "A4071B1426AB1",
            "AB7B914242B79",
            "CAB564A8A3A03",
            "3230528CC8C70",
            "282704C88C393",
            "1700418C5BA42",
        ],
        [
            1, 1, 3, 8, 5, 10, 1, 15, 1, 1, 1, 1, 1,
            1, 1, 1, 13, 1, 1, 8, 1, 7, 1, 12, 1,
            1, 13, 13, 1, 6, 1, 7, 1, 1, 1, 1,
            1, 1, 1, 1, 1, 1, 9, 6, 1, 7,
            1, 2, 1, 2, 1, 1, 11, 1, 1,
            1, 21, 1, 5, 1, 1, 5, 1,
            1, 1, 1, 15, 1, 1, 1,
            1, 1, 9, 1, 10, 1,
            1, 1, 4, 1, 28,
            1, 1, 1, 1,
            1, 14, 7,
            1, 1,
            1,
        ],
    ),
    "O": (
        [
            "1C90600660803",
            "39C252644A471",
            "1395252AA48BB",
            "13132957A7062",
            "393B552070746",
            "264820207BBB8",
            "527066064188B",
            "95A7A447A8BB8",
            "5974CA7AC188B",
            "5C7AA484525C9",
            "CAA7B81626CAC",
            "931B39C06499C",
            "C1831C524633C",
            "B8B1399370115",
        ],
        [
            2, 1, 8, 1, 1, 1, 14, 12, 4, 1, 1, 1, 1,
            2, 1, 18, 1, 1, 1, 1, 9, 1, 1, 4, 5,
            2, 3, 1, 20, 11, 1, 1, 1, 1, 1, 1,
            2, 1, 1, 1, 1, 1, 12, 1, 5, 1,
            2, 1, 14, 10, 7, 1, 13, 1, 1,
            2, 1, 1, 1, 10, 1, 1, 8,
            2, 1, 1, 1, 1, 1, 1,
            2, 1, 1, 16, 5, 1,
            2, 1, 1, 20, 1,
            2, 1, 1, 15,
            4, 1, 10,
            4, 1,
            2,
        ],
    ),
}

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    for name, (rows, freq) in boards.items():
        ans = check(name, rows, freq)
        ink = [["."] * len(r) for r in rows]
        for (x, y), (u, v) in ans:
            ink[y][x] = "R" if u > x else "D"
            ink[v][u] = "L" if u > x else "U"
        print("Unique solution, partner directions", "/".join("".join(s) for s in ink))
    assert not list(allfour())
    embeds()
    print("All fifteen grids have unique solutions. The two joint upper bounds passed.")
