"""Verify all finite comparisons and integer roundings from the block proof.

The general inequalities, as opposed to these numerical instances, are in
the companion Lean files. No packages are needed.
"""
from csv import DictReader
from fractions import Fraction
from itertools import combinations_with_replacement
from math import isqrt,prod
from pathlib import Path

def value(n,s):
    """n entries, including zero padding. Compute without any division rounding."""
    a,t=divmod(n,s)
    b=[a+1]*t+[a]*(s-t)+[0]*(n-s)
    q=[n-3+4*x for x in b]
    P=prod(q)
    val=P-sum(x*(P//d) for x,d in zip(b,q))
    return val,s,b,P

def result(n):
    assert n>=23 and n%4==3
    u=n-3
    (U,s,b,P),(other,*_),*_=sorted((value(n,j)for j in range(1,n+1)),reverse=True)
    if isqrt(U)**2==U:
        assert n==91
        return
    W=U*n**3//(n**3+8)
    assert other<=W
    # Allow even unavailable pairs among the two positive levels.
    a=n//s
    for x,y in [(a,a),(a,a+1),(a+1,a+1),(0,a),(0,a+1)]:
        q,r=u+4*x,u+4*y
        d=q*r
        slope=16*U*d-4*P*u*(q+r)
        assert (slope if x else -slope)>=(U-W)*d*d
        if x in b and y in b and (x!=y or b.count(x)>=2):
            z=b[:]
            z.remove(x);z.remove(y)
            direct=prod(u+4*k for k in z)*(8-16*sum(Fraction(k,u+4*k)for k in z))
            assert direct*d*d==slope
    step=1<<(n-1)
    D=(isqrt(W)//step)*step
    assert D**2<=W<(D+step)**2 and D**2<U
    return n,s,U,W,D

def rows():
    for n in range(23,120,4):
        v=result(n)
        if v:yield v

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use ordinary Python with assertions enabled.')
    values=list(rows())
    with Path(__file__).with_name('block-bounds.csv').open()as f:
        table=[tuple(map(int,v.values()))for v in DictReader(f)]
    assert values==table and len(values)==24
    print('Checked all 24 bounds. The order 91 block maximum is a square.')
