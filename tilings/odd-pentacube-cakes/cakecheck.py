"""Verify an odd cake directly from its coordinates, using only Python."""
from collections import Counter
from itertools import product, permutations
from pathlib import Path
import sys
blocks={
    'R':'000 001 011 012 101',
    'S':'000 001 002 010 102',
    'G':'000 001 011 111 112',
    'A':'000 001 010 101 110',
    'M':'000 001 002 011 101',
    'T':'000 001 002 011 021',
    'W':'000 001 011 012 022',
    'Z':'000 001 011 021 022',
    'K':'000 001 002 010 100',
    'H':'000 001 010 101 102',
    'B':'000 001 002 011 111',
    'Q':'000 001 010 011 100',
    'U':'000 001 002 010 012',
    'V':'000 001 002 010 020',
}
def canon(t):
    # Translate the smallest point to the origin.
    u=sorted(t);x,y,z=u[0]
    return tuple((a-x,b-y,c-z) for a,b,c in u)
def rotations(s):
    pairs={(0,1,2),(1,2,0),(2,0,1)}
    return {canon((a*p[i],b*p[j],c*p[k]) for p in s)
        for i,j,k in permutations((0,1,2)) for a,b,c in product((-1,1),repeat=3)
        if (a*b*c==1)==((i,j,k)in pairs)}
def check(file):
    title,*data=Path(file).read_text().splitlines()
    t,k,h,m=title.split()
    h=int(h);m=int(m)
    assert t=='cake' and m==len(data) and m>0 and m%2 and h>0
    sample=[tuple(int(a)for a in p)for p in blocks[k].split()]
    pieces=rotations(sample)
    if k in ('R','S','G','H'):
        assert not pieces & rotations([(-x,y,z)for x,y,z in sample])
    taken=set()
    for line in data:
        v=[tuple(map(int,p.split(',')))for p in line.split()]
        assert len(v)==len(set(v))==5 and canon(v)in pieces
        assert taken.isdisjoint(v)
        taken.update(v)
    base={(x,y)for x,y,z in taken}
    assert taken=={(x,y,z) for x,y in base for z in range(h)}
    assert base=={(-y,x)for x,y in base}=={(y,x)for x,y in base}
    assert (0,0)in base
    seen={(0,0)};order=[(0,0)]
    for x,y in order:
        for p in [(x+1,y),(x-1,y),(x,y-1),(x,y+1)]:
            if p in base and p not in seen:seen.add(p);order.append(p)
    assert seen==base
    side=max(x for x,y in base)
    print(m,k,'pieces,',len(taken),'cells,',h,'layers,',len(base),'cells per layer.')
    axis=range(-side,side+1)
    for y in axis:print(''.join('#'if(x,y)in base else '.'for x in axis))
    print('Checked piece orientations, exact coverage, connectivity and all eight symmetries.')
    return h,m,base
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    for name in sys.argv[1:] or [Path(__file__).with_name('cake-R-5-45.txt')]:
        check(name)
