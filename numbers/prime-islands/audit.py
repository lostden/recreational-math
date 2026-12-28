"""Check the examples, boundary factors, large-component list and count identities.
A local audit only. Use the two C++ counts to check every small component.
Manas Agarwal with OpenAI Codex. Python 3.10+, no external packages.
"""
from pathlib import Path
from collections import Counter,defaultdict
from csv import DictReader
from examples import component,examples
root=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O.")
def rows(name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as fp:
        yield from DictReader(fp)
def values(r,names):
    return tuple(int(r[x]) for x in names.split())
target={}
for n,f,x,y,size,mn in examples:
    cells,border=component(n,f,x,y)
    assert len(cells)==size and min(cells.values())==mn
    for pos,v in cells.items():target[n,f,size,mn,*pos]=(v,'prime','')
    for pos,(v,p) in border.items():target[n,f,size,mn,*pos]=(v,'composite',str(p))
for r in rows('examples'):
    key=values(r,'order first_label island_size least_prime x y')
    assert target.pop(key)==(int(r['label']),r['kind'],r['smallest_factor'])
assert not target
expected={}
sizes={}
for r in rows('counts'):
    n,f,p,i=values(r,'order first_label prime_cells islands')
    h={int(k[5:]):int(v) for k,v in r.items() if k.startswith('size_')}
    assert min(h.values())>=0 and sum(h.values())==i and sum(k*v for k,v in h.items())==p
    assert (n,f) not in sizes
    sizes[n,f]=h
    if n>=17:
        assert f==1
        for k,v in h.items():
            if k>=12 and v:expected[n,k]=v
last=max(n for n,f in sizes)
assert set(sizes)=={(n,1) for n in range(1,last+1)}|{(15,f)for f in range(3,40,2)}
assert all(sizes[n,1][12]==0 for n in range(1,17)) and sizes[17,1][12]==1
loc=set()
got=Counter()
for r in rows('large'):
    n,f,k,v,x,y=values(r,'order first_label island_size least_prime x y')
    assert f==1 and k>=12 and n>=17 and (n,v) not in loc
    a,b=component(n,f,x,y)
    assert len(a)==k and min(a.values())==a[x,y]==v
    loc.add((n,v));got[n,k]+=1
assert dict(got)==expected
hist=defaultdict(dict)
for r in rows('filtered'):
    n,m,u,p,i,k,v=values(r,'order number_of_prime_filters first_label prime_cells islands size islands_of_size')
    assert n==12 and 2<=m<=8 and u==[5,7,11,13,17,19,23][m-2] and k>0 and v>0
    h=hist[m,p,i]
    assert k not in h
    h[k]=v
assert len(hist)==7 and {m for m,p,i in hist}==set(range(2,9))
for (m,p,i),h in hist.items():
    assert sum(h.values())==i and sum(k*v for k,v in h.items())==p
    assert max(h)==[42,80,437,588,617,2102,2781][m-2]
assert sizes[20,1][13]==1 and sizes[21,1][13]==4
assert all((21,v) in loc for _,_,_,_,_,v in examples[4:])
print('Seven diagrams, all exterior factors,',len(loc),'large-island records and count identities passed through order',last)
