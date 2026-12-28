"""Can You Find 39 -- finite checks for the proof by Manas Agarwal with OpenAI Codex.
Run with Python 3.9 or later, e.g. python check.py. No packages needed.
This checks the arithmetic. The existence argument in the note is mathematical.
"""
from collections import Counter
from itertools import combinations
from math import comb, isqrt

def subsets(seq):
    for k in range(1, len(seq)+1):
        yield from combinations(seq, k)

# Enumerate actual choices of positions. The count is periodic in t modulo 6.
expected = {
    (): (382,301,260,301,382,422),
    (2,): (383,342,302,302,342,383),
    (3,): (343,342,342,343,342,342),
    (2,3): (343,343,344,343,343,344)
}
for small, row in expected.items():
    n = 10 - len(small)
    for t in range(n+1):
        residues = small + (-1,)*t + (1,)*(n-t)
        count = len(small) + sum(sum(c)%6 in (1,5) for c in subsets(residues))
        formula = len(small) + sum(comb(n,j) for j in range(n+1)
                    for s in [0]+[sum(c) for c in subsets(small)]
                    if (j-t+s)%6 in (1,5))
        assert count == formula == row[t%6]
    print('Small primes', small, 'upper bounds', row)

# Sums as 0/1 coefficient vectors, represented by their nonempty supports.
S = tuple(range(10))
sign = (1,)*5 + (-1,)*5
swap = (1,)*4 + (-1,1) + (-1,)*4
def balance(c, values):
    return sum(values[i] for i in c)

forms = [c for c in subsets(S) if abs(balance(c,sign)) in (1,5)]
assert len(forms) == len(set(forms)) == 422
assert all((i,) in forms for i in S)
assert all(balance(c,swap)%5 for c in forms)
assert all(set(a) != set(b) for a,b in combinations(forms,2))
print('Balances outside p=5', sorted(Counter(balance(c,sign) for c in forms).items()))
print('Balances at p=5', sorted(Counter(balance(c,swap) for c in forms).items()))

# A small numerical example. Trial division is sufficient here.
def prime(n):
    return n >= 2 and all(n%d for d in range(2,isqrt(n)+1))

example = (83, 307, 337, 827, 967, 1613, 2309, 2377, 2647, 8273)
assert len(set(example)) == 10 and all(map(prime, example))
for k, goal in [(1, 279), (2, 269)]:
    values = {sum(c) for c in subsets(example) if len(c)>=k and prime(sum(c))}
    print('Example with at least', k, 'terms:', len(values), 'distinct prime sums')
    assert len(values) == goal
# Additional example found after the note was sent. Rebuild the sums by
# iterating over bit masks and check primality with a sieve as well.
later = (67, 463, 487, 683, 1033, 1607, 3413, 4127, 4973, 6247)
assert len(set(later)) == 10 and all(map(prime, later))
top = sum(later)
sieve = bytearray([1]) * (top + 1)
sieve[0] = sieve[1] = 0
for d in range(2, isqrt(top) + 1):
    if sieve[d]:
        for e in range(d*d, top + 1, d):
            sieve[e] = 0
for k, goal in [(1, 284), (2, 274)]:
    values = {sum(c) for c in subsets(later) if len(c) >= k and prime(sum(c))}
    by_mask = set()
    for mask in range(1, 1 << 10):
        if bin(mask).count("1") < k:
            continue
        s = sum(x for i, x in enumerate(later) if (mask >> i) & 1)
        if sieve[s]:
            by_mask.add(s)
    assert values == by_mask and len(values) == goal
    print('Later example with at least', k, 'terms:', len(values), 'distinct prime sums')
print('All checks passed.')
