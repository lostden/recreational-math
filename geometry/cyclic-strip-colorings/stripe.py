"""Cyclic strip colourings. Inputs B=b^2 and C=c^2 are rational numbers.
No drawing or floating-point comparisons are used in a proof.
"""
from fractions import Fraction as F
from itertools import count
from collections import defaultdict
def height2(B,C):
    return 1-(1+C-B)**2/(4*C)
def band(k,B,C,m):
    """Necessary and sufficient for the m-th gap in the nonobtuse theorem.
    The unknown in the interval is (height / strip width)^2.
    """
    p=k*m+1;q=p+k-2
    lo=max(p*p,p*(p-1)+(p-(p-1)*B)/C)
    hi=min(q*q,(k-1)**2*B/C)
    return lo,hi
def choices(k,B,C):
    B,C=F(B),F(C)
    assert k>=3 and 0<C<=B<=1 and B+C>=1
    H2=height2(B,C)
    for m in count():
        if (m*k+1)**2*C>(k-1)**2*B:break
        lo,hi=band(k,B,C,m)
        if lo<=hi:yield m,H2/hi,H2/lo
def isosceles(k):
    """All intervals of squared short-side lengths for sides 1,1,c."""
    assert k>=3
    yield F(1,(k-1)**2),F(1)
    for m in count(1):
        p=k*m+1
        l=F(1,k*(2*k-3)*m+(k-1)**2)
        u=min(F((k-1)**2,p*p),F(k*(k-2),p*(p-1)))
        # The two ratios u/l decrease with m >= 1.
        if l>u:break
        yield l,u
def union(intervals):
    items=[]
    for l,r in sorted(intervals):
        if not items or l>items[-1][1]:items.append([l,r])
        else:items[-1][1]=max(items[-1][1],r)
    return list(map(tuple,items))
b0=F('0.992076')
# k, number of strip widths in b, left and right endpoints for c
ranges=[
    (6,83,F('.05862'),F('.0595')),
    (6,77,F('.0595'),F('.064')),
    (6,53,F('.064'),F('.093')),
    (6,23,F('.093'),F(1,5)),
    (5,54,F('.07155'),F('.0734')),
    (5,49,F('.0734'),F('.0809')),
    (5,39,F('.0809'),F('.1016')),
    (5,19,F('.1016'),F('.2')),
    (5,9,F('.2'),F(1,4)),
    (4,27,F('.10357'),F('.11')),
    (4,23,F('.11'),F('.129')),
    (4,19,F('.129'),F('.156')),
    (4,11,F('.156'),F('.27')),
    (4,7,F('.27'),F(1,3)),
    (3,8,F('.22508'),F('.248')),
    (3,5,F('.28768'),F('.3968')),
]
def slack(k,N,B,C):
    p=N-k+2
    H4=4*C-(C+1-B)**2
    v=N*N*H4
    return v-4*B*C*p*p,v-4*B*C*p*(p-1)-4*B*(p-(p-1)*B)
def run():
    assert union(isosceles(3))==[(F(1,31),F(1,30)),(F(1,22),F(1,14)),(F(1,13),F(1))]
    for k in range(3,7):
        print('k =',k,'isosceles intervals for c squared:',[(str(a),str(b))for a,b in union(isosceles(k))])
    parts=defaultdict(list)
    for k,N,l,r in ranges:
        assert (N+1)%k==0 and 1<N*l<N*r<=(k-1)*b0 and l+b0>1
        assert N*N>4*(N-k+1)
        v=min(z for c in (l,r)for b in (b0,F(1))for z in slack(k,N,b*b,c*c))
        assert v>=0,(k,N,v)
        parts[k].append((l,r))
        print('k',k,'N',N,'c',l,'to',r,'minimum slack',v)
    for k,l in [(6,F('.05862')),(5,F('.07155')),(4,F('.10357'))]:
        assert union(parts[k])==[(l,F(1,k-1))]
        assert b0*b0+F(1,(k-1)**2)>1
    print('All rational endpoint checks passed.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Please enable assertions.')
    run()
