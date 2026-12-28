"""Verify the named pentacubes and an odd box with exactly one hand of each.
Uses the Python standard library. Coordinates start at 0. One tile per line.
"""
from itertools import product, permutations, combinations,combinations_with_replacement
from collections import Counter
from pathlib import Path
import sys

def piece(text):
    return tuple(tuple(map(int,p)) for p in text.split())
tiles={
    'A':piece('000 001 010 101 110'),
    'R':piece('000 001 011 012 101'),
    'G':piece('000 001 011 111 112'),
    'X':piece('001 010 011 012 021'),
    'M':piece('000 001 002 011 101'),
    'S':piece('000 001 002 010 102'),
}
def normalize(shape):
    m=tuple(map(min,zip(*shape)))
    return tuple(sorted(tuple(a-b for a,b in zip(p,m))for p in shape))
def orientations(shape,reverse=False):
    out=set()
    for axes in permutations(range(3)):
        parity=sum(i>j for i,j in combinations(axes,2))
        for signs in product((-1,1),repeat=3):
            if (-1)**(parity+int(reverse))!=signs[0]*signs[1]*signs[2]:continue
            s=tuple(tuple(p[j]*t for j,t in zip(axes,signs))for p in shape)
            out.add(normalize(s))
    return out
forms={k:orientations(t)for k,t in tiles.items()}
for k in ('G','R','S'):
    forms['-'+k]=orientations(tiles[k],True)
    assert forms[k].isdisjoint(forms['-'+k])
assert forms['A']==orientations(tiles['A'],True)
assert len(forms['A'])==24 and len(forms['R'])==24
assert not (forms['R']&forms['A'])
def smaller(bound):
    # A layer has no room for a nonplanar piece. We include it anyway.
    return [(a,b,c) for a in range(1,5*bound,2) if a**3<5*bound
        for b in range(a,5*bound//(a*a)+1,2) if a*b*b<5*bound
        for c in range(b,5*bound//(a*b)+1,2) if a*b*c%5==0 and a*b*c<5*bound]
def distinct_colors(k):
    return all(len(set(tuple(x%2 for x in p)for p in t))==5 for t in forms[k])
def read(name):
    header,*lines=Path(name).read_text().splitlines()
    dims=tuple(map(int,header.split()))
    assert len(dims)==3 and all(x>0 and x%2 for x in dims)
    rows=[];used=set()
    for j,line in enumerate(lines):
        k,*rest=line.split()
        t=tuple(tuple(map(int,p.split(',')))for p in rest)
        assert len(t)==5 and all(len(p)==3 for p in t)
        assert normalize(t)in forms[k],(j,k)
        assert not (set(t)&used),j
        used.update(t)
        rows.append((k,t))
    assert used==set(product(*(range(x)for x in dims)))
    assert len(used)==5*len(rows)
    return dims,rows
def check(name):
    dims,rows=read(name)
    counts=Counter(k for k,_ in rows)
    print(dims,len(rows),'tiles',dict(counts))
    if set(counts)=={'A','R'}:
        assert all(distinct_colors(k) for k in counts)
        assert len(rows)==45 and sorted(dims)==[5,5,9]
        small=smaller(len(rows))
        assert small
        for a,b,c in small:
            assert (a+1)*(b+1)*(c+1)//8>a*b*c//5
        assert min(min(p) for _,t in rows for p in t)==0
        assert sum(all(x%2==0 for x in p) for _,t in rows for p in t)==45
        print('Every piece covers one all-even cell.',len(small),'smaller dimension triples excluded.')
    print('OK')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled')
    for f in sys.argv[1:] or [Path(__file__).with_name('A-R.txt')]:check(f)
