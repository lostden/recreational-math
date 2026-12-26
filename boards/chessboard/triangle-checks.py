"""A check on George Jelliss's cut from a7/a8 to g1/h1.
Submitted by Manas Agarwal. I used OpenAI Codex to find the tilings,
write the proofs and run the checks. Use Python 3.10+ without -O.
All positions are fixed. Allow each piece to turn over. Either choice
of tromino is allowed. A 3 marks it in a drawing and a 1 marks the
single cell. Print all dissections by adding --all to the command.
"""

from collections import Counter
from itertools import product
from sys import argv

NAMES = "FILNPTUVWXYZ"
patterns = {
    "F": ".##/##./.#.",
    "I": "#####",
    "L": "#/#/#/##",
    "N": "..##/###.",
    "P": "##/##/#.",
    "T": "###/.#./.#.",
    "U": "#.#/###",
    "V": "#../#../###",
    "W": "#../##./.##",
    "X": ".#./###/.#.",
    "Y": "####/.#..",
    "Z": "##./.#./.##",
    "1": "#",
}
board = set(product(range(8), repeat=2))


def orient(word):
    pieces = set()
    X = {
        (x, y)
        for y, line in enumerate(word.split("/"))
        for x, c in enumerate(line)
        if c == "#"
    }
    for i in range(8):
        if i == 4:
            X = {(-x, y) for x, y in X}
        a, b = map(min, zip(*X))
        pieces.add(tuple(sorted((x - a, y - b) for x, y in X)))
        X = {(-y, x) for x, y in X}
    return sorted(pieces)


def below(p):
    return sum(p) < 7


def combinations_for(kind):
    # Every row of this exact-cover problem consists of the name of a
    # piece and its squares. Keep only rows entirely on one side of the cut.
    pieces = patterns | {"3": "##/#." if kind == "L" else "###"}
    cols = list(pieces) + sorted(board)
    index = {p: 0 for p in cols}
    entries = []
    for h, word in pieces.items():
        for T in orient(word):
            a, b = map(max, zip(*T))
            for x, y in product(range(8 - a), range(8 - b)):
                S = [(x + u, y + v) for u, v in T]
                if len(set(map(below, S))) > 1:
                    continue
                if h == "1" and below(S[0]):
                    continue
                if h == "3" and not below(S[0]):
                    continue
                row = [h] + S
                for r in row:
                    index[r] |= 1 << len(entries)
                entries.append(row)
    remove = []
    for L in entries:
        d = 0
        for p in L:
            d |= index[p]
        remove.append(~d)

    def pick(available, unfilled):
        if not unfilled:
            yield {}
            return
        low = len(entries) + 1
        # Finish the smaller triangle first. Among the remaining cells,
        # use the one with the fewest surviving placements.
        first = {p for p in unfilled if below(p)}
        for p in first or unfilled:
            d = index[p] & available
            k = d.bit_count()
            if k == 0:
                return
            if k < low:
                low = k
                options = d
        while options:
            b = options & -options
            options -= b
            i = b.bit_length() - 1
            h, *P = entries[i]
            for solution in pick(available & remove[i], unfilled - set(P)):
                solution[h] = set(P)
                yield solution

    # As the available pieces have total area 64 and each is used at
    # most once, covering every square forces every piece to be used.
    yield from pick((1 << len(entries)) - 1, board)


def inside(P):
    for x, y in P:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = x + dx, y + dy
            if p not in board or below(p) != below((x, y)):
                return False
    return True


def classify(solution):
    A, B = solution["3"], solution["1"]
    keys = ["all"]
    if (0, 0) in A:
        keys.append("small corner")
    if (7, 7) in B:
        keys.append("large corner")
    if (0, 0) in A and (7, 7) in B:
        keys.append("both corners")
    if inside(A):
        keys.append("3 inside")
    if inside(B):
        keys.append("1 inside")
    if inside(A) and inside(B):
        keys.append("both inside")
    if all(abs(x - u) + abs(y - v) > 1 for x, y in A for u, v in B):
        keys.append("no side")
    if all(max(abs(x - u), abs(y - v)) > 1 for x, y in A for u, v in B):
        keys.append("apart")
    if all(0 < x < 7 and 0 < y < 7 for x, y in A | B):
        keys.append("inside board")
    return keys


def drawing(solution):
    result = {p: h for h, T in solution.items() for p in T}
    return "".join(result[x, y] for y in range(7, -1, -1) for x in range(8))


def enumerate_triangles(kind, verbose=False):
    counts = Counter()
    diagrams = {}
    for solution in combinations_for(kind):
        assert set(solution) == set(NAMES + "31")
        keys = classify(solution)
        counts.update(keys)
        s = drawing(solution)
        assert s not in diagrams
        diagrams[s] = keys
        if verbose:
            print(kind, s)
    return counts, diagrams


def main():
    for k in ["L", "I"]:
        counts, diagrams = enumerate_triangles(k, "--all" in argv)
        print(k, counts)
        assert counts["both corners"] == counts["both inside"] == 0
        assert counts["all"] == (468 if k == "L" else 180)
        assert counts["apart"] == (368 if k == "L" else 164)
        for s in examples[k]:
            assert s in diagrams
            print(k, s, diagrams[s])


examples = {
    "L": [
        "IIIIIXUUWVVVXXXUWW1VTXUULWWVTTTZL33FTZZZL3FFFZPPLLNNFYPPNNNYYYYP",
        "IIIIIUUULYYYYUXULNYF1XXXLNNFFFXTLLN3FTTTVZN33WWTVZZZPPWWVVVZPPPW",
        "LLLLUUX1NWWLUXXXNNWWUUXTIN3WFTTTIN33FFFTIVVVZFPPIVZZZYPPIVZYYYYP",
    ],
    "I": [
        "PPPZZFFYIPPZFFYYINZZXFTYINNXXXTYI3NLXTTTI3NLWVVVU3ULWW1VUUULLWWV",
        "WWTTTUULNWWTZZULNNWTZUULIN3ZZXLLIN3FXXXYIV3FFX1YIVFFPPYYIVVVPPPY",
    ],
}
if __name__ == "__main__":
    main()
