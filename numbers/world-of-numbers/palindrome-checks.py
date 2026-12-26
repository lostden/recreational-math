"""Checks for Xinyao Chen's questions on WON plate 223.
Submitted by Manas Agarwal. OpenAI Codex helped derive the formulas,
wrote these checks and ran them.

Python 3.10 or later, standard library only. Run without -O.
    python palindrome-checks.py
To repeat the rankings through base 12 or through base 20, add
--rank 12 or --rank 20. The latter may take several minutes.
"""

from collections import Counter
from heapq import nlargest

from sys import argv


def integer(digits, b):
    x = 0
    for d in digits:
        assert 0 <= d < b
        x = x * b + d
    return x


def show(n, b):
    assert 2 <= b <= 36
    out = ""
    while n:
        n, d = divmod(n, b)
        out = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[d] + out
    return out or "0"


def make(b, n, r, even, odd):
    # Position i is counted from the right, starting at zero.
    room = [(n + r - 1 - i) // r for i in range(r)]
    need = [even if i % 2 == 0 else odd for i in range(r)]
    P = [0] * n
    for i in range((n + 1) // 2):
        j = n - 1 - i
        a, c = i % r, j % r
        assert room[a] == room[c] and need[a] == need[c]
        if i == j:
            digit = need[a]
        else:
            step = 2 if a == c else 1
            deficit = need[a] - (room[a] - step) * (b - 1)
            digit = max(int(i == 0), -(-deficit // step))
        assert 0 <= digit < b
        P[i] = P[j] = digit
        need[a] -= digit
        room[a] -= 1
        if i != j:
            need[c] -= digit
            room[c] -= 1
    assert not any(need) and not any(room)
    return P


def formula(b, family, k=1):
    assert b >= 3 and k >= 1
    q = b - 1
    if family == "A":
        # k consecutive copies of the two digits for (b-1)^2.
        d = (b ** (2 * k) - 1) * q // (b + 1)
        if b % 4 == 1:
            P = [q] * (k * q)
        elif b % 4 == 3:
            P = make(b, k * (q // 2 + 1), 2 * k, q * q // 4, q * q // 4)
        elif b % 4 == 0 and k % 2 == 0:
            P = make(b, k * b + 1, 2 * k, (b // 2 - 1) * q + 1, (b // 2) * q - 1)
        else:
            P = make(b, k * b - 1, 2 * k, (b // 2) * q, (b // 2 - 1) * q)
    elif family == "B":
        d = (b**k - 1) * q
        if b % 4 == 3:
            P = make(b, k * (q // 2) + 1, k, q * q // 2, q * q // 2)
        elif k % 2:
            P = [q] * (k * q)
        else:
            u = q // 2 + 1
            v = q - u
            L = k * (u + 1) - 1
            if b % 4 == 2 and k % 4 == 0:
                L += 2
            P = make(b, L, k, b * u - v, b * v - u)
    elif family == "C":
        d = (b * b - 1) ** 2
        P = [q] * (2 * b)
        P[0] = P[-1] = 1
        P[2] = P[-3] = b - 2
    else:
        raise ValueError
    x = integer(P, b)
    assert P[0] and P == P[::-1] and x % d == 0
    return d, P, x // d


def minimum(b, d, last):
    # Independent of the formulas. For a proposed length the bit in
    # position v records whether the unused places can give residue v.
    mask = (1 << d) - 1
    for n in range(1, last + 1):
        S = [(pow(b, i, d) + pow(b, n - 1 - i, d)) % d for i in range(n // 2)]
        if n % 2:
            S.append(pow(b, n // 2, d))
        A = [1] * (len(S) + 1)
        for i in range(len(S) - 1, 0, -1):
            old = A[i + 1]
            row = old
            for j in range(1, b):
                r = j * S[i] % d
                row |= (old << r | old >> (d - r)) & mask
            A[i] = row
        h = 0
        sol = []
        for i, c in enumerate(S):
            for j in range(int(i == 0), b):
                t = (h - j * c) % d
                if (A[i + 1] >> t) & 1:
                    sol.append(j)
                    h = t
                    break
            else:
                break
        if len(sol) == len(S):
            assert h == 0
            P = sol + sol[: n // 2][::-1]
            x = integer(P, b)
            assert x % d == 0 and x > 0 and len(P) == n
            return x // d
    raise ValueError((b, d, last))


def examples():
    for b, f, k in [(8, "B", 3), (12, "B", 3), (12, "A", 2), (12, "C", 1)]:
        d, P, m = formula(b, f, k)
        assert m == minimum(b, d, len(P))
        print("base", b, show(d, b), "x", show(m, b), "=", show(d * m, b))


def check():
    # Large parameter tests verify palindromicity and divisibility.
    # Small ones also run the exhaustive search.
    counts = Counter()
    for b in range(3, 52):
        for family in "ABC":
            for k in range(1, 2 if family == "C" else 22):
                d, P, m = formula(b, family, k)
                counts[family] += 1
                if d <= 130000 and len(P) < 85:
                    ans = minimum(b, d, len(P))
                    assert ans == m, (b, family, k, d, P, show(ans * d, b))
                    counts["compared"] += 1
    print(dict(counts))


def ranking(b):
    # Strictly below b^4. Multiples of b have no positive palindrome.
    families = [formula(b, f, k)[0] for f, k in [("A", 2), ("B", 3), ("C", 1)]]
    top = nlargest(4, ((minimum(b, d, 4 * b + 8), d) for d in range(1, b**4) if d % b))
    print("base", b, [(show(d, b), show(m, b)) for m, d in top], flush=True)
    if b >= 6 and b % 2 == 0:
        assert {d for _, d in top[:3]} == set(families)
        assert top[2][0] > top[3][0]
    return top


if __name__ == "__main__":
    examples()
    check()
    if "--rank" in argv:
        for b in range(4, 1 + int(argv[argv.index("--rank") + 1])):
            if b <= 12 or b % 2 == 0:
                ranking(b)
