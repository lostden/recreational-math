"""Check the A and G tiling, its three L decompositions, and the size filter."""
from itertools import permutations,product,combinations
from pathlib import Path
from collections import Counter
from exclude import keys,turns,levels,pivot,shade,histogram,smaller,shifts
def orientations(k):
    t=[tuple(map(int,p))for p in keys[k].split()]
    for I in permutations(range(3)):
        for s in product([-1,1],repeat=3):
            if s[0]*s[1]*s[2]!=(-1)**sum(a>b for a,b in combinations(I,2)):continue
            yield shifts([tuple(p[i]*u for i,u in zip(I,s))for p in t])
def proof():
    levels()
    assert smaller(117)==[(5,9,11)] and smaller(147,True)==[]
    allowed={k:set(orientations(k))for k in keys}
    assert all(allowed[k]==set(turns(k))for k in keys)
    head,*lines=Path(__file__).with_name('AG117.txt').read_text().splitlines()
    assert head=='5 9 13'
    data=[]
    for line in lines:
        k,*rest=line.split()
        t=tuple(tuple(map(int,p.split(',')))for p in rest)
        assert len(t)==5 and all(len(p)==3 for p in t)
        assert shifts(t)in allowed[k]
        data.append((k,t))
    assert [k for k,t in data]==['A']*80+['G']*37
    assert sorted(p for k,t in data for p in t)==list(product(range(5),range(9),range(13)))
    counts=Counter(shade(pivot(t))for k,t in data)
    assert [counts[j]for j in range(8)]==histogram((5,9,13))+[0]*4
    print('117 pieces, 80 A and 37 G. 585 cells, all covered once.')
    print('Unpaired classes',counts)
    for x in [0,2,4]:
        t0=[tuple((y,z)for a,y,z in t if a==x)for k,t in data]
        L=[u for u in t0 if u]
        assert len(L)==39 and all(len(u)==3 and all(max(r)-min(r)==1 for r in zip(*u))for u in L)
        assert all(not u or pivot(t)[0]==x for u,(k,t)in zip(t0,data))
        print('Layer',x,Counter(k for (k,t),u in zip(data,t0)if u))
    split=[j for j,(k,t)in enumerate(data,1)if len({x for x,y,z in t})==3]
    assert split==[93,94,95,104,117]
    print('Pieces in both odd layers',split)
    return data
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    proof()
