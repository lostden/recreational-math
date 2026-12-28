"""Expand each representative, verify it against all 180 patterns, and pair."""
from itertools import product
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys
def board(n):
    for i in range(n):
        for j in range(n):
            for di,dj in ((0,1),(1,0),(1,1),(1,-1)):
                if 0<=i+4*di<n and 0<=j+4*dj<n:
                    yield tuple(1<<((i+di*h)*n+j+dj*h)for h in range(5))
def masks(L):
    a,b,c,d,e=L
    return ((a+b+d+e,c),(a+c+e,b+d),(a+e,b+c+d))
LINES=list(board(7))
TESTS=[M for L in LINES for M in masks(L)]
assert len(TESTS)==180
def read(f):
    for row in Path(f).read_text().splitlines():
        S,P,H=map(int,row.split())
        assert not(S&P|S&H|P&H)
        assert S.bit_count()<=4 and H.bit_count()<=4 and P.bit_count()<=10
        assert all(pegs&(S|P) or cylinders&(S|H)for pegs,cylinders in TESTS)
        yield S,P,H
def position(i,k):
    a,b=divmod(i,7)
    if k&1:a,b=b,a
    if k&2:a=6-a
    if k&4:b=6-b
    return 7*a+b
moves=[[1<<position(i,k)for i in range(49)]for k in range(8)]
def bits(x):
    while x:
        t=x&-x
        yield t.bit_length()-1
        x-=t
@lru_cache(None)
def turn(x,k):
    row=moves[k]
    return sum(row[i]for i in bits(x))
def image(a,k):return tuple(turn(m,k)for m in a)
def orbit(a):return {image(a,k)for k in range(8)}
def inventory(a):return tuple(m.bit_count()for m in a)
def ids(a):
    S,P,H=a
    yield from bits(S|P)
    for q in bits(S|H):yield q+49
def pairs(aa,bs):
    indexes=[bytearray((len(bs)+7)//8)for _ in range(98)]
    for i,b in enumerate(bs):
        for j in ids(b):indexes[j][i//8]|=1<<(i%8)
    both=[int.from_bytes(f,'little')for f in indexes]
    for a in aa:
        bad=0
        for j in ids(a):
            bad|=both[j]
        for i in bits(((1<<len(bs))-1)^bad):yield a,bs[i]
def pairorbit(a,b):
    return {tuple(sorted((image(a,k),image(b,k))))for k in range(8)}
def get(f):
    raw=list(read(f))
    aa={min(orbit(a))for a in raw}
    bs=sorted({b for a in aa for b in orbit(a)})
    print('Raw, distinct, oriented',len(raw),len(aa),len(bs),flush=True)
    for x in (aa,bs):print(sorted(Counter(map(inventory,x)).items()),flush=True)
    return sorted(aa),bs
def main(f,saveto):
    aa,bs=get(f)
    ps={min(pairorbit(a,b))for a,b in pairs(aa,bs)}
    print('Mutual locks',len(ps))
    print('Ordered on numbered board',sum(2*len(pairorbit(a,b))for a,b in ps))
    print('Sizes',Counter(tuple(sorted((sum(inventory(a)),sum(inventory(b)))))for a,b in ps))
    print('Overlaps',Counter((a[1]&b[2]|a[2]&b[1]).bit_count()for a,b in ps))
    print('Orbit sizes',Counter(len(pairorbit(a,b))for a,b in ps))
    if ps:
        p=sorted(ps,key=lambda a:(sum(x.bit_count() for b in a for x in b),a))
        print(p[0])
        with open(saveto,'w')as out:
            for a,b in p:print(*a,*b,file=out)
if __name__=='__main__':main(*sys.argv[1:])
