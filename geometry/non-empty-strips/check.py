"""Numerical illustration for the non-empty strips proof, Python 3.10+.
Manas Agarwal with OpenAI Codex. MIT license. No data files required.

The two-page proof covers every N without a computer. Here we build actual
chords, verify every projection gap for small polygons and test the counting
argument on several examples. Floating point results are illustrations only.
"""
from math import pi, sin, cos, sqrt, hypot, comb
from itertools import combinations
from collections import Counter
from random import Random
def vertex(i,m,r):
    return (r*cos(2*pi*i/m), r*sin(2*pi*i/m))
def families(n):
    m=n*n
    r=n/(2*pi)
    points=[vertex(j,m,r) for j in range(m)]
    result=[[] for _ in range(m)]
    for i,j in combinations(range(m),2):
        x,y=points[i]
        u,v=points[j]
        t=pi*((i+j)%m)/m
        a,b=cos(t),sin(t)
        d=x*a+y*b
        assert abs(u*a+v*b-d)<1e-10
        result[(i+j)%m].append(d)
    assert sum(map(len,result))==comb(m,2)
    return list(map(sorted,result))
def gap_check(n):
    r=n/(2*pi)
    m=n*n
    for f in families(n):
        for h in range(1,int(m/(2*pi))+1):
            rad=h/(2*n)
            assert f[h-1]+r<=rad+1e-10 and r-f[-h]<=rad+1e-10
            # On an interval the h-th closest offset has its maximum
            # at a boundary or between offsets h steps apart.
            assert all(f[j+h]-f[j]<=2*rad+1e-10 for j in range(len(f)-h))
def example(n,h):
    m=n*n
    r=n/(2*pi)
    rng=Random(1837+n)
    points=[]
    while len(points)<m:
        p=(rng.uniform(-r,r),rng.uniform(-r,r))
        if hypot(*p)<=r and all(hypot(p[0]-x,p[1]-y)>=.01 for x,y in points):
            points.append(p)
    hits=Counter()
    for u,f in enumerate(families(n)):
        t=pi*u/m
        for x,y in points:
            v=x*cos(t)+y*sin(t)
            for d in sorted(f,key=lambda d:abs(v-d))[:h]:
                assert abs(d-v)<=h/(2*n)+1e-10
                hits[u,d]+=1
    assert sum(hits.values())==h*m*m
    left=sum(max(k-2*h+1,0) for k in hits.values())
    second=sum(k*(k-1) for k in hits.values())
    rich=sum(k>=2*h for k in hits.values())
    assert 2*left>m*m and second<=h*(1+600*h)*m*m
    assert left*left<=rich*second and 4*h*(1+600*h)*rich>m*m
    print("N",n,"h",h,"lines selected at least",2*h,"times:",rich)
def small():
    r=1/pi
    assert r<.5 and r/sqrt(2)<.25
    r=3/(2*pi)
    f=sorted(r*cos(2*pi*k/9) for k in range(1,5))
    assert f[1]+r<=1/3 and f[-1]>0
    assert all(b-a<1/3 for a,b in zip(f,f[1:]))
    assert 9*(9+4)>3*comb(9,2)
if __name__=='__main__':
    if not __debug__: raise RuntimeError("Run without -O")
    small()
    for n in range(3,15):gap_check(n)
    for n,h in [(3,1),(4,2),(6,3),(8,2),(11,1),(12,6)]:example(n,h)
    print("Small cases, gaps and sample counts checked.")
