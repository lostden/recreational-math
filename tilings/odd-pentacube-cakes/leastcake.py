"""Verify the least possible odd R cake. Python 3.10+ standard library.

This is a second calculation, independent of the SAT search. No time limits,
guessed outline, convexity or restrictions on holes are used.
"""
from cakecheck import canon,rotations,blocks,check
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
from itertools import product
from time import monotonic
tile=[tuple(map(int,p))for p in blocks['R'].split()]
ways=sorted(rotations(tile))
assert len(ways)==24 and len({tuple(q%2 for q in p)for p in tile})==5
directions=((-1,0),(1,0),(0,-1),(0,1))
@lru_cache(None)
def orbit(x,y):
    return frozenset({(i*a,j*b)for a,b in [(x,y),(y,x)]for i,j in product((-1,1),repeat=2)})
def enumerate_bases(maximum):
    # Breadth first on actual cell sets. Retain a set of each area once.
    pools=defaultdict(set)
    pools[1].add(frozenset({(0,0)}))
    for area in range(1,maximum+1,4):
        level=pools.pop(area,set())
        yield area,level
        for region in level:
            edges={tuple(sorted((abs(x+i),abs(y+j))))for x,y in region for i,j in directions if (x+i,y+j)not in region}
            for a,b in edges:
                add=orbit(a,b)
                size=area+len(add)
                if size<=maximum:pools[size].add(region|add)
def moves(region,h):
    points=sorted((x,y,z)for x,y in region for z in range(h))
    index={p:i for i,p in enumerate(points)}
    # Reject as soon as one point has no placement at all.
    inc=[0]*len(points)
    mask=[]
    for i,(x,y,z)in enumerate(points):
        for w in ways:
            ids=[]
            for a,b,c in w:
                v=index.get((x+a,y+b,z+c))
                if v is None:break
                ids.append(v)
            else:
                m=1<<len(mask)
                for j in ids:inc[j]|=m
                mask.append(sum(1<<j for j in ids))
        if not inc[i]:return None
    return mask,inc
def cover(mask,inc):
    allcells=(1<<len(inc))-1
    allrows=(1<<len(mask))-1
    def setbits(w):
        while w:
            i=w & -w
            yield i.bit_length()-1
            w^=i
    blocked=[0]*len(mask)
    for j,t in enumerate(mask):
        for i in setbits(t):blocked[j]|=inc[i]
    count=0
    def rec(left,live):
        nonlocal count
        count+=1
        if not left:return True
        size=1000
        for j in setbits(left):
            opts=live & inc[j]
            if not opts:return False
            d=opts.bit_count()
            if d<size:
                size=d;best=opts
                if size==1:break
        for i in setbits(best):
            if rec(left^mask[i],live & ~blocked[i]):return True
        return False
    if rec(allcells,allrows):raise ValueError('Unexpected smaller cake.')
    return count
def proof():
    start=monotonic()
    h,n,b=check(Path(__file__).with_name('cake-R-5-45.txt'))
    assert h==5 and n==45
    assert b=={(x,y)for x,y in product(range(-3,4),repeat=2)if min(abs(x),abs(y))<3}
    totals=Counter()
    # Nonflat piece, so h >= 3. Every allowed projection has at least
    # two squares, hence at least 5 by square symmetry and odd area.
    for area,level in enumerate_bases(5*(n-2)//3):
        if area==1:continue
        for h in range(3,5*(n-2)//area+1,2):
            if h*area%5:continue
            m=h*area//5
            hist=Counter()
            for f in sorted(level,key=lambda t:sorted(t)):
                hist['all']+=1
                parity=Counter((x%2,y%2)for x,y in f)
                if max(parity.values())*((h+1)//2)>m:
                    hist['parity']+=1;continue
                pair=moves(f,h)
                if pair is None:
                    hist['local']+=1;continue
                hist['exact']+=1
                hist['nodes']+=cover(*pair)
            assert hist['all']==hist['parity']+hist['local']+hist['exact']
            totals.update(hist)
            print('height',h,'area',area,'tiles',m,dict(hist),round(monotonic()-start,2),flush=True)
    print('Summary',dict(totals))
    print('Minimum: 45 R pentacubes.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    proof()
