"""Reconstruct an optimal A + R odd box by first-gap search. No dependencies."""
from checkbox import orientations,tiles
from functools import lru_cache
from itertools import product
from collections import Counter
from pathlib import Path

dims=9,5,5
universe=list(product(*map(range,dims)))
index={p:i for i,p in enumerate(universe)}
starts=[[]for p in universe]
def even(p):return not any(x%2 for x in p)
for k in 'AR':
    for t in orientations(tiles[k]):
        offset=t[0]
        for i,origin in enumerate(universe):
            row=tuple(tuple(x-y+z for x,y,z in zip(p,offset,origin))for p in t)
            if all(p in index for p in row)and any(map(even,row)):
                # Every piece must cover exactly one all-even cell.
                mask=sum(1<<index[p]for p in row)
                starts[i].append((mask,k,row))
for a in starts:a.sort()
@lru_cache(None)
def fill(left,want):
    if not left:return () if not want else None
    i=(left&-left).bit_length()-1
    for mask,k,row in starts[i]:
        if left&mask!=mask:continue
        rest=fill(left^mask,want.replace(k,''))
        if rest is not None:return ((k,row),)+rest
    return None
def solve():
    a=fill((1<<len(universe))-1,'AR')
    assert a and len(a)==45
    return sorted(a,key=lambda z:z[0])
def serialize(rows):
    return '9 5 5\n'+''.join(k+' '+' '.join(','.join(map(str,p))for p in t)+'\n'for k,t in rows)
if __name__=='__main__':
    rows=solve()
    f=Path(__file__).with_name('A-R.txt')
    assert serialize(rows)==f.read_text()
    print('Reproduced every placement.',Counter(k for k,t in rows))
