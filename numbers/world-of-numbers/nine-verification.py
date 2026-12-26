"""WON plate 96. Checking the extremes and reproducing the table.
Submitted by Manas Agarwal. I used OpenAI Codex to develop the arguments,
find the multipliers and write and run these checks.

Use Python 3.10 or later, without -O. Standard library only.

    python nine-verification.py

This checks the whole table as an upper certificate and proves the two
extremes independently. It does not repeat every minimality test.
To regenerate all the least multipliers, first run the supplied C# listing.
In the directory of the resulting regular.csv, use

    python nine-verification.py --build regular.csv

The new table is called rebuilt.csv. When the supplied table is also
present, the two are compared. Use a writable folder without a previous
rebuilt.csv. To check only the 412 exceptional rows, use --exceptional.
"""

from sys import argv
from collections import Counter
from itertools import product, permutations
from functools import lru_cache
from pathlib import Path


def special(r):
    f = 9 * (10**r - 1)
    return [
        n
        for n in range(((123456789 + f - 1) // f) * f, 987654322, f)
        if "".join(sorted(str(n))) == "123456789"
    ]


def possible(L, r):
    # Fold the columns of a palindrome by residue modulo r. The carries
    # give necessary conditions. Each surviving set of totals is then
    # tested digit by digit, including the restrictions on the first digit.
    # At these lengths every cyclic carry is between 1 and the maximum column length.
    room = [(L - 1 - i) // r + 1 for i in range(r)]
    for t in product(range(1, max(room) + 1), repeat=r):
        S = [10 * v - t[i - 1] for i, v in enumerate(t)]
        if any(
            s < 0 or s > 9 * room[i] or s != S[(L - 1 - i) % r] for i, s in enumerate(S)
        ):
            continue
        z = 2 * t[-1] + sum(((L - 1 - i) // r) * s for i, s in enumerate(S))
        if z % 18 == 0:
            yield S


def pal_length(n, r, L):
    f = 9 * (10**r - 1)
    # We reach this routine only if the sole possible column total is
    # 81. Start at the all-nines number. A variable is the amount to
    # subtract from one pair of opposite digits (or the center).
    assert n % f == 0
    k = n // f
    ids = {}
    demand = []
    var = []
    base = []
    for i in range((L + 1) // 2):
        j = L - 1 - i
        a, b = sorted([i % r, j % r])
        if a not in ids:
            ids[a] = len(ids)
            demand.append(9 * ((L - 1 - a) // r + 1) - 81)
            base.append(None)
        g = ids[a]
        cost = 2 if a == b and i != j else 1
        w = 10**i + (10**j if i != j else 0)
        if base[g] is None:
            base[g] = w * pow(cost, -1, f) % f
        assert (w - cost * base[g]) % f == 0
        var.append((g, cost, ((w - cost * base[g]) // f) % k, w))
    # Within each mirror group the positions have the same value mod f,
    # per unit of column deficit. This is checked above. Subtract the
    # known part before dividing by f and working with the smaller k.
    R = 10**L - 1 - sum(s * a for s, a in zip(demand, base))
    assert R % f == 0
    need = (R // f) % k
    mask = (1 << k) - 1

    def extend(i, D):
        g, c, v, w = var[i]
        for d in range(min(8 if i == 0 else 9, D[g] // c), -1, -1):
            tail = D[:g] + (D[g] - d * c,) + D[g + 1 :]
            yield tail, d * v % k, d * w

    room = [[0] * len(demand) for i in range(len(var) + 1)]
    for i in range(len(var) - 1, -1, -1):
        g, c, v, w = var[i]
        room[i] = room[i + 1].copy()
        room[i][g] += 9 * c

    # Each bit represents an achievable residue in the remaining positions.
    @lru_cache(None)
    def reachable(i, D):
        if any(a > b for a, b in zip(D, room[i])):
            return 0
        if i == len(var):
            return int(not any(D))
        u = 0
        for tail, v, z in extend(i, D):
            a = reachable(i + 1, tail)
            u |= (a << v | a >> (k - v)) & mask
            if u == mask:
                break
        return u

    D = tuple(demand)
    P = 10**L - 1
    for i in range(len(var)):
        for tail, v, z in extend(i, D):
            new = (need - v) % k
            if reachable(i + 1, tail) >> new & 1:
                need = new
                P -= z
                D = tail
                break
        else:
            reachable.cache_clear()
            return None
    assert not any(D) and need == 0 and str(P) == str(P)[::-1] and P % n == 0
    reachable.cache_clear()
    return P // n


def exceptional():
    result = {}
    for r, start, end in [(3, 27, 45), (5, 45, 49), (4, 25, 38)]:
        left = special(r) if r != 4 else [715698423]
        for L in range(start, end + 1):
            sums = list(possible(L, r))
            if r == 4 and L % 2:
                # This one number is also divisible by 121. For an odd
                # palindrome the alternating digit sum must then be a
                # multiple of 121, by expansion around -1.
                assert left[0] % 121 == 0
                sums = [S for S in sums if (S[0] - S[1] + S[2] - S[3]) % 121 == 0]
            if not sums:
                continue
            assert sums == [[81] * r]
            for n in left:
                m = pal_length(n, r, L)
                if m:
                    assert n not in result
                    result[n] = m
            left = [n for n in left if n not in result]
            print("Period", r, "length", L, "left", len(left), flush=True)
            if not left:
                break
        assert not left
    assert len(result) == 412
    return result


def pal(x):
    return str(x) == str(x)[::-1]


def direct_maximum():
    # Independent of the residue program. In lengths 45 to 49, any
    # palindrome divisible by 899991 has each of its five columns
    # summing to 81. Only 45,47 and 49 can work.
    n = 243897561
    assert n == 271 * 899991
    assert (10**45 - 1) % n

    def cuts(L, i):
        # Enumerate the ten deficits of one column, totaling nine.
        weight = [10**j + 10 ** (L - 1 - j) for j in range(i, L, 5)]
        assert len(weight) == 10

        def visit(j, left, total):
            if j == 9:
                yield total + left * weight[j]
                return
            top = min(8, left) if j == 0 and i == 0 else left
            for d in range(top + 1):
                yield from visit(j + 1, left - d, total + d * weight[j])

        return list(visit(0, 9, 0))

    P = 10**47 - 1
    assert all((P - x) % n for x in cuts(47, 0))
    P = 10**49 - 1
    best = {}
    for v in cuts(49, 1):
        best[v % n] = max(best.get(v % n, -1), v)
    ans = min(P - u - best[(P - u) % n] for u in cuts(49, 0) if (P - u) % n in best)
    assert ans % n == 0 and pal(ans)
    return ans // n


def read(path):
    data = {}
    with open(path, encoding="utf-8-sig") as f:
        assert next(f).strip() == "number,multiplier"
        for line, t in zip(f, permutations("123456789"), strict=True):
            n, m = map(int, line.split(","))
            assert str(n) == "".join(t)
            data[n] = m
    assert len(data) == 362880
    return data


def check(data):
    minimum = [(n, m) for m in range(1, 5) for n in data if pal(n * m)]
    assert minimum == [(154863729, 4), (172863549, 4)]
    maximum = direct_maximum()
    assert maximum == 4920057400656007339081180889709266096351
    assert all(0 < m <= maximum and pal(m * n) for n, m in data.items())
    assert [n for n, m in data.items() if m == maximum] == [243897561]
    print("Minimum", minimum)
    print("Maximum", maximum, "at 243897561")
    print("Checked", len(data), "witnesses")
    print(
        "Product lengths",
        sorted(Counter(len(str(m * n)) for n, m in data.items()).items()),
    )
    print("Palindromic multipliers", sum(pal(m) for m in data.values()))
    print("Largest of these", max((m, n) for n, m in data.items() if pal(m)))


if __name__ == "__main__":
    supplied = Path("multipliers.csv")
    if "--exceptional" in argv:
        exceptional()
    elif "--build" in argv:
        data = read(argv[argv.index("--build") + 1])
        large = exceptional()
        assert {n for n, m in data.items() if not m} == large.keys()
        data.update(large)
        check(data)
        if supplied.exists():
            assert data == read(supplied)
            print("All entries agree with the supplied file.")
        with open("rebuilt.csv", "x", encoding="ascii") as f:
            print("number,multiplier", file=f)
            for n, m in data.items():
                print(n, m, sep=",", file=f)
    else:
        check(read(supplied))
