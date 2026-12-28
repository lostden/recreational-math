"""Arithmetic checks for Nested simplices at a fixed volume ratio.
Manas Agarwal with OpenAI Codex. Python 3.10+, standard library, no floats.
The paper contains the proof. The finite examples here illustrate it.
"""
from itertools import combinations, combinations_with_replacement, product
from math import prod, comb
from random import Random

def det(rows):
    """Bareiss elimination with exact integer division."""
    a = [list(row) for row in rows]
    n = len(a)
    sign = prev = 1
    for j in range(n-1):
        r = next((i for i in range(j,n) if a[i][j]),None)
        if r is None:
            return 0
        if r != j:
            a[r],a[j] = a[j],a[r]
            sign *= -1
        p = a[j][j]
        for i in range(j+1,n):
            for k in range(j+1,n):
                a[i][k],rem = divmod(a[i][k]*p - a[i][j]*a[j][k],prev)
                assert rem == 0
        prev = p
    return sign*a[-1][-1]

def level(n,top,bottom):
    """Return k, sum w, and lambda^k as a ratio of integers."""
    w = list(range(n-3,0,-2))
    for k in range(1,len(w)+1):
        v = top*prod(w[:k])
        lo = w[k] if k < len(w) else 0
        hi = w[k-1]
        if lo**k * bottom <= v <= hi**k * bottom:
            return k,sum(w[:k]),v,bottom
    raise AssertionError

def check(rows):
    n = len(rows)
    b = sum(rows[0])
    assert b > 0 and all(len(row)==n and sum(row)==b and min(row)>=0 for row in rows)
    D = abs(det(rows))
    assert D <= b**n
    k,s,x,y = level(n,D,b**n)
    total = 0
    for a in range(1,n//2+1):
        for S in combinations(range(n),a):
            v = sorted((sum(row[j] for j in S) for row in rows),reverse=True)
            assert D <= prod(v[:a])*prod(b-z for z in v[a:])
            edges = sum(abs(t-z) for t,z in combinations(v,2))
            scale = a*(n-a)*b
            # Compare edges/scale with 1 + (sum w - k*lambda)/(n-1).
            gap = (s+n-1)*scale - (n-1)*edges
            assert gap >= 0 and gap**k*y >= (k*scale)**k*x
            total += 1
    return total

def sharp(n,lam,den):
    """Equality on the one-dimensional limit. The columns are scaled."""
    w = list(range(n-3,0,-2))
    b = den*prod(w)
    row = lambda i,z: tuple((b-z)*(j==0)+z*(j==i) for j in range(n))
    rows = [row(0,b)]+[row(i,min(b,lam*b//(den*t))) for i,t in enumerate(w,1)]
    rows += [row(i,b) for i in range(len(rows),n)]
    D = abs(det(rows))
    assert 0 < D <= b**n
    v = [r[0] for r in rows]
    edges = sum(abs(t-z) for t,z in combinations(v,2))
    k,s,x,y = level(n,D,b**n)
    assert (lam**k)*y == x*(den**k)
    assert edges*den == b*((n-1+s)*den - k*lam)

def faces(n):
    """The limiting configuration has three coincident outer vertices."""
    p = n-2
    # In dimension p-1 use a unit coordinate simplex.
    simplex = [tuple(int(i==j) for j in range(p-1))+(1,) for i in range(p)]
    outer = simplex + [simplex[0],simplex[0]]
    measure = lambda X: sum(abs(det(c)) for c in combinations(X,p))
    assert measure(outer)==3
    for a in range(1,8):
        inner = [tuple(7*z for z in r) for r in outer]
        inner[-1] = tuple(a*u+(7-a)*v for u,v in zip(simplex[0],simplex[1]))
        assert measure(inner) == (4*7-a)*7**(p-1)

def main():
    if not __debug__:raise RuntimeError("Run without -O.")
    options = [tuple(c.count(j) for j in range(4))
               for c in combinations_with_replacement(range(4),2)]
    count = sum(check(A) for A in product(options,repeat=4))
    assert count == 100000
    rng = Random(834)
    more = 0
    for n in range(5,11):
        for _ in range(18):
            arr = [rng.choices(range(n),k=17) for i in range(n)]
            A = [[row.count(j) for j in range(n)] for row in arr]
            more += check(A)
    print("Cut comparisons:",count,"exhaustive at order four and",more,"additional.")
    for n in range(4,24):
        for i in range(1,3*(n-3)+1):sharp(n,i,3)
    print("One-dimensional limit attained in",sum(3*(n-3)for n in range(4,24)),"tests.")
    for n in range(4,12):faces(n)
    print("Codimension-two formula verified in 56 limiting examples.")

if __name__ == '__main__':
    main()
