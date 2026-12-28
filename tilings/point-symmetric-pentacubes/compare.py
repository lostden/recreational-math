"""Check the catalogues, the witnesses and optionally both exhaustive searches.

With no arguments this verifies every witness but not minimality.
Run with the names of the two full output files to compare both enumerations.
Pass --more after those two file names to compare both extension searches.
"""
from gather import *
from rebuild import read,anchored
from functools import lru_cache
from itertools import chain
from collections import deque

def directions():
    for j in range(3):
        for s in [-1,1]:
            yield tuple(s*int(i==j) for i in range(3))
steps=list(directions())
def flood(A,x):
    q=[x]
    done={x}
    while q:
        x,y,z=q.pop()
        for u,v,w in steps:
            a=x+u,y+v,z+w
            if a in A and a not in done:done.add(a);q.append(a)
    return done
def cavity(A):
    coords=list(zip(*A))
    a=tuple(min(q)-1 for q in coords)
    outside=set(it.product(*(range(t,max(q)+2)for t,q in zip(a,coords))))-set(A)
    return len(outside-flood(outside,a))
def test_input():
    a=list(catalogue())
    b=list(read())
    assert len(a)==len(b)==29
    for (k,p,G),(label,q,both) in zip(a,b):
        assert k==label and p==tuple(sorted(q)) and (G==allops)==both
        t,v=placements(p,G)
        roots,offsets=anchored(q,both)
        assert {frozenset(j)for j in v}==offsets
        assert {frozenset(j)for j in t}==set(roots)
    print('All 29 sets of starting and translated pieces agree.')
def check(first=None,other=None):
    test_input()
    A,B=readall(['examples.txt'],81)
    C,D=readall(['only.txt'],81)
    rows=table(A,B)
    assert len(rows)==29
    assert sum(map(len,A.values()))==389
    assert sum(map(len,B.values()))==361
    assert len(set.union(*B.values()))==359
    assert len({orient(t,allops) for k in A for t in A[k]})==387
    assert sum(1 for row in open('examples.txt'))==389
    assert sum(1 for row in open('only.txt'))==11
    with open('counts.csv',newline='')as f:
        reader=csv.reader(f)
        next(reader)
        assert [list(map(str,row))for row in rows]==list(reader)
    assert set(C)=={k for k,n,t,s,o,m in rows if not o}
    for k,n,t,s,o,m in rows:
        if o:continue
        v,=C[k]
        assert len(v)==n+2 and len(sym(v,allops))==2
    assert not any(cavity(s) for u in [B,D] for t in u.values() for s in t)
    print('389 minimum tiling records, 361 solid records, 359 distinct solids.')
    print('All 11 extra examples have inversion only, at the next odd size.')
    print('No enclosed component of empty cells in the two witness lists.')
    if first is not None:
        E,F=readall([first],81)
        assert A==E and B==F
        print('First minimum search agrees with every record.')
    if other is not None:
        E,F=readall([other],101)
        assert A==E and B==F
        print('Second minimum search agrees with every record.')
    return A,C
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    files=[f for f in sys.argv[1:]if f!='--more']
    A,C=check(*files)
    if '--more'in sys.argv[1:]:
        from extensions import compare
        compare(A,C)
