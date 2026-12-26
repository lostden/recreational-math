"""Can You Find 41, updated counts for Shyam Sunder Gupta.
Submitted by Manas Agarwal with help from OpenAI Codex.

Run this text with Python 3.10 or newer. It uses only the standard library.
Trial division checks every center. It may take a couple of minutes.
"""
from math import isqrt

# N, A, B, C, number of different twin pairs, require a positive value at every x
rows = [
    # Earlier examples from the first note.
    (1_000, 12, -11_178, 1_419_918, 261, False),
    (100_000, 3, 231, -18_074_833_962, 12_790, False),
    (100_000, 3, 213, 150_855_582, 11_723, True),
    # Update
    (1_000, 3, 6_339, -3_720_462, 282, False),
    (10_000, 3, 243, -48_535_548, 1_896, False),
    (100_000, 3, 94_005, -17_338_426_740, 12_837, False),
    (1_000, 18, -13_308, 3_138_702, 265, True),
    (10_000, 18, -154_428, 331_901_262, 1_698, True),
    (100_000, 3, 82_245, -78_510, 11_804, True),
]


def primes_through(limit):
    sieve = bytearray([1]) * (limit + 1)
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            sieve[p*p::p] = bytes((limit - p*p) // p + 1)
    return [p for p in range(2, limit + 1) if sieve[p]]


def check(n, a, b, c, expected, positive):
    values = [(a*x + b)*x + c for x in range(1, n+1)]
    if positive and min(values) <= 0:
        raise ValueError("The polynomial does not stay positive.")
    centers = {abs(y) for y in values}
    primes = primes_through(isqrt(max(centers) + 1))

    def twin(m):
        if m < 4 or m % 2:
            return False
        for p in primes:
            if p*p > m+1:
                break
            r = m % p
            if (r == 1 and m-1 != p) or (r == p-1 and m+1 != p):
                return False
        return True

    good = {m for m in centers if twin(m)}
    hits = sum(abs(y) in good for y in values)
    if len(good) != expected:
        raise ValueError((n, a, b, c, expected, len(good)))
    print(n, a, b, c, "hits", hits, "different pairs", len(good),
          "minimum signed value", min(values), flush=True)


if __name__ == "__main__":
    for row in rows:
        check(*row)
