"""Independent checks of the tiles, witnesses and remaining exact-cover cases.

Only the exact-cover stage needs an external library (python-sat).
Coordinates in a witness are x,y,z separated by spaces, five per piece.
"""
from collections import Counter,defaultdict
from itertools import combinations,permutations,product
from pathlib import Path
from time import monotonic
import sys
from batchcheck import home,minima,labels

O=(0,0,0)
def points(line):
    return tuple(tuple(map(int,t.split(',')))for t in line.split())
def origin(t,p):
    x,y,z=p
    return tuple((a-x,b-y,c-z)for a,b,c in t)
def images(t,proper=False):
    for a in permutations(range(3)):
        sign=(-1)**sum(i>j for i,j in combinations(a,2))
        for b in product([-1,1],repeat=3):
            if proper and b[0]*b[1]*b[2]!=sign:continue
            yield tuple(sorted(tuple(z[i]*j for i,j in zip(a,b))for z in t))
def shape(t):return tuple(sorted({tuple(sorted(map(abs,p),reverse=True)) for p in t}))
def make(z):return {a for p in z for a, in images([p])}
def connected(t):
    open0=[next(iter(t))];live=set(open0)
    for x,y,z in open0:
        for p in [(x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)]:
            if p not in live and p in t:live.add(p);open0.append(p)
    return len(live)==len(t)
def norm(t):
    t=tuple(sorted(t))
    return origin(t,t[0])
def variants(t,proper=False):
    return {norm(u) for u in images(t,proper)}
records={}
for line in (home/'pentacubes.txt').read_text().splitlines():
    k,b,*xyz=line.split()
    t=tuple(tuple(map(int,xyz[i:i+3]))for i in range(0,len(xyz),3))
    assert k not in records and len(set(t))==len(t)==5 and connected(t)
    assert b in ('24','48')
    records[k]=(t,b=='24')
assert len(records)==29
def witness(k,rows):
    t,p=records[k]
    assert all(norm(x)in variants(t,p)for x in rows)
    cells=set(sum(rows,()))
    assert len(cells)==5*len(rows) and len(rows)%2==1
    assert O in cells and connected(cells)
    assert cells==make(shape(cells))
    return shape(cells)
def check_answers():
    shapes={}
    for k,(t,p) in records.items():
        shifts=variants(t)
        if k.endswith('m'):
            assert not p and records[k[:-1]]==(t,True)
            continue
        assert p==(len(shifts)>len(variants(t,True)))
        assert p==(k+'m'in records)
        v=min(shifts)
        assert v not in shapes
        shapes[v]=k
    assert len(shapes)==23
    assert set(records)==set(minima)|{'X','T','W','Z','P09','P22'}
    for k,n in minima.items():
        file=f'{k}-{n}.txt'
        base=home/'witnesses'
        if not base.is_dir():base=home
        rows=[points(t)for t in (base/file).read_text().splitlines()]
        assert len(rows)==n
        z=witness(k,rows)
        print(k,n,len(z),'orbits',sum(1 for t in rows if O in t),'central piece')
    print('All 23 upper witnesses passed.')

def residue_counts(t):
    return Counter(tuple(x%2 for x in q)for q in t)
def obstruction(k,s):
    t,_=records[k]
    a=residue_counts(make(s));b=residue_counts(t)
    n=sum(a.values())//5
    if max(a.values())>max(b.values())*n:return 'parity count'
    if sorted(b.values())==[1,1,1,2]:
        p=next(x for x in b if b[x]==2)
        if all(sum(i!=j for i,j in zip(x,p))<=1 for x in b):
            for i in range(3):
                if sum((-1)**x[i]*a[x] for x in a)%3:return 'alternating planes'
            for x in product([0,1],repeat=3):
                z=sum([6,1,-4,6][sum(t!=w for t,w in zip(x,y))]*a[y] for y in a)
                if z%15 or z<0:return 'parity equations'
    return ''
def placements(k,s):
    t,proper=records[k]
    tiles=variants(t,proper)
    cells=make(s)
    rows=[]
    for x,y,z in sorted(cells):
        for r in sorted(tiles):
            b=tuple((a+x,g+y,c+z)for a,g,c in r)
            if O in b and b!=min(images(b,proper)):continue
            if all(q in cells for q in b):rows.append(b)
    return cells,rows
def exact(k,n,s,solver,limit):
    from pysat.solvers import Solver
    cells,rows=placements(k,s)
    assert n*5==len(cells)
    by=defaultdict(list)
    for i,r in enumerate(rows,1):
        for x in r:by[x].append(i)
    unknown=False;total=0
    for choose in by[O]:
        with Solver(name=solver)as query:
            query.add_clause([choose])
            for p in sorted(cells):
                query.add_clause(by[p])
                for i,j in combinations(by[p],2):query.add_clause([-i,-j])
            if limit:
                query.conf_budget(limit)
                ans=query.solve_limited()
            else:ans=query.solve()
            total+=query.accum_stats()['conflicts']
            if ans is None:unknown=True
            if ans:
                sol=[rows[j-1]for j in query.get_model()if j>0]
                assert witness(k,sol)==s
                f=Path('discovery-'+k+'-'+str(n)+'.txt')
                f.write_text('\n'.join(' '.join(','.join(map(str,p))for p in r)for r in sol)+'\n')
                return 'YES',total
    return ('unresolved' if unknown else 'NO'),total

def problems(paths):
    for f in paths:
        for line in Path(f).read_text().splitlines():
            if line.startswith('unfinished '):
                _,k,n,z=line.split(' ',3)
                x=tuple(sorted(points(z)))
                assert len(x)==len(set(x)) and x==shape(x) and len(make(x))==5*int(n)
                yield k,int(n),x
            elif line.startswith('incomplete '):
                _,n,*v=line.split()
                x=tuple(sorted((p//86**2,p//86%86,p%86)for p in map(int,v)))
                assert len(x)==len(set(x)) and x==shape(x) and len(make(x))==5*int(n)
                yield 'P22',int(n),x
def key(k,n,s):
    return k+' '+str(n)+' '+' '.join(','.join(map(str,x)) for x in s)
def process(paths,solver,limit):
    todo=sorted(set(problems(paths)),key=lambda r:(r[1],r[0],r[2]))
    missing=0
    for k,n,s in todo:
        code=key(k,n,s)
        t=monotonic()
        msg=obstruction(k,s)
        if msg:answer='NO'
        else:
            print('trying',k,n,flush=True)
            answer,c=exact(k,n,s,solver,limit)
            msg=f'{solver} {c} conflicts'
        print(answer,code,'|',msg,'in',round(monotonic()-t,2),'seconds',flush=True)
        if answer=='YES':raise SystemExit('Found a solution')
        missing+=answer!='NO'
    print(len(todo),'distinct input boards of which',missing,'remain unresolved',flush=True)
    if missing:raise SystemExit(2)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled.')
    if len(sys.argv)==1:check_answers()
    else:
        paths=[]
        for s in sys.argv[3:]:
            p=Path(s)
            paths+=sorted(p.glob('*.log'))if p.is_dir()else [p]
        assert paths
        process(paths,sys.argv[1],int(sys.argv[2]))
