"""Checks for WON plates 70, 218 and 229.

Submitted by Manas Agarwal. OpenAI Codex helped develop the proofs,
wrote the programs and ran the checks.

Use Python 3.10 or later, standard library only, without -O.
    python number-checks.py
Long roots, comparisons and sums use integers throughout.
"""

from collections import Counter
from decimal import Decimal, localcontext
from math import isqrt


def frequencies():
    # For n=1 the root is from De Geest's table.
    highs = [1, 6, 5, 2, 9, 0, 7, 4, 3, 8]
    change = [-1, 1] * 5
    assert (
        sorted(highs) == sorted(d + e for d, e in zip(highs, change)) == list(range(10))
    )
    # Polynomial coefficients from highest down.
    root = [1, -2, 2, -2, 2, -1]
    square = [0] * 11
    terms = [0] * 11
    for i, x in enumerate(root):
        for j, y in enumerate(root):
            square[i + j] += x * y
    for i, (d, e) in enumerate(zip(highs, change)):
        terms[i] += d
        terms[i + 1] += 9 * e - d
    assert terms == square
    for n in range(1, 401):
        b = 10**n
        r = 32043 if n == 1 else (b - 1) * (b**4 - b**3 + b**2 - b + 1) // 3
        answer = str(r * r)
        if n >= 2:
            assert answer == "".join(
                str(d) * (n - 1) + str(d + e) for d, e in zip(highs, change)
            )
        assert Counter(answer) == {str(j): n for j in range(10)}
        if n <= 3:
            print(r, "squared is", answer)
    print("Polynomial identity checked. Tested all n from 1 to 400.")


def fives():
    for n in range(401):
        x = int("5" * n + "6")
        assert 9 * x - 4 == 2 ** (n + 1) * 5 ** (n + 2)
        assert 5 ** (n + 2) - 2 ** (n + 1) > 4
        assert isqrt(x) ** 2 < x
    print("No square in the first 401 tests of plate 218.")


def digitsum(n, b):
    """Sum of the digits of weight b in integers from 0 to n-1."""
    q, r = divmod(n, 10 * b)
    t, u = divmod(r, b)
    return 45 * b * q + b * t * (t - 1) // 2 + t * u


def block(a, howmany, even):
    """Sum exactly howmany palindromes with the given prefix width.
    Here a = 10**k and labels run from a to a+howmany-1.
    """
    assert 0 <= howmany <= 9 * a
    n = a + howmany
    w = (10 if even else 1) * a
    result = w * howmany * (a + n - 1) // 2
    b = 1 if even else 10
    while b <= a:
        result += (digitsum(n, b) - digitsum(a, b)) * (a // b)
        b *= 10
    return result


def actual(a, n):
    """Exact sum at index n using complete and partial blocks."""
    s = 0
    u = 1
    while u < a:
        s += block(u, 9 * u, False) + block(u, 9 * u, True)
        u *= 10
    assert 222 * s == 121 * a**3 - 1120 + 999 * (a == 1)
    m = n - (2 * a - 2)
    return s + block(a, min(9 * a, m), False) + block(a, max(0, m - 9 * a), True)


def direct():
    # A separate check by building each palindrome digit by digit.
    s = 0
    threshold = 1
    i = 0
    crossings = []
    for k in range(5):
        a = 10**k
        for even in (False, True):
            start = s
            for t in range(a, 10 * a):
                x = str(t)
                p = int(x + (x if even else x[:-1])[::-1])
                i += 1
                s += p
                if s >= threshold:
                    assert s >= threshold > s - p
                    threshold *= 10
                    crossings.append(i)
                if i < 200 or i % 197 == 0:
                    assert s - start == block(a, t - a + 1, even)
            assert s - start == block(a, 9 * a, even)
    print("Direct enumeration through palindrome", i, "agrees with the digit sums.")
    return crossings


def indices():
    tiny = direct()
    # Tuples are (h,r,t) with c = h+sqrt(r/111).
    cases = [(1, 212, 1), (1, 2210, 1), (10, 1220, 5)]
    with localcontext() as context:
        context.prec = 32
        for h, r, t in cases:
            print("Limit", h + (Decimal(r) / 111).sqrt())
    exceptional = []
    close = []
    a = 1
    for k in range(1501):
        row = []
        for j, (h, r, t) in enumerate(cases):
            j1 = isqrt(r * a * a // 111) + 1
            n0 = h * a + j1 - 2
            # 222 times a lower bound on S(n0)-10**(3*k+j)
            lower = (
                t * a * (111 * j1 * j1 - r * a * a) - 1120 - 2775 * (k + (j == 2)) * a
            )
            n = n0
            if k <= 12 or lower <= 0:
                goal = 10**j * a**3
                if k and lower <= 0:
                    close.append((k, j))
                before = actual(a, n0 - 1)
                here = actual(a, n0)
                after = actual(a, n0 + 1)
                assert before < goal <= after
                if k:
                    assert 222 * (here - goal) >= lower
                if here < goal:
                    n += 1
                    exceptional.append((k, j, n, here, after))
            if 3 * k + j < len(tiny):
                assert n == tiny[3 * k + j]
            row.append(n)
        if k < 10:
            print(k, *row)
        a *= 10
    assert close == [(1, 0), (3, 0)]
    assert exceptional == [(3, 0, 2381, 999986482, 1001369313)]
    print("Of 4503 crossings, the only +1 correction is", exceptional)
    print("S(22) =", actual(10, 22))


if __name__ == "__main__":
    frequencies()
    fives()
    indices()
