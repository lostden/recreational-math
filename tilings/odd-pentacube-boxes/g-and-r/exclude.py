"""Fresh box search for G with R. Requires python-sat and Python 3.10+.
G and G' denote the two hands specified in check.py.
No limits on conflicts. Only a completed UNSAT result excludes a box.
"""
from itertools import product
from collections import deque
from pathlib import Path
from time import perf_counter
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
import sys
pieces={"G'":'000 001 011 111 112','R':'000 001 011 012 101'}
def shift(t):
    m,n,h=map(min,zip(*t))
    return tuple(sorted((x-m,y-n,z-h) for x,y,z in t))
def orbit(k):
    points=tuple(tuple(map(int,p))for p in pieces["G'"if k=="G"else k].split())
    if k=='G':points=tuple((-x,y,z)for x,y,z in points)
    todo=deque([shift(points)])
    done=set(todo)
    while todo:
        a=todo.popleft()
        yield a
        for b in (shift([(x,z,-y)for x,y,z in a]),shift([(y,-x,z)for x,y,z in a])):
            if b not in done:
                done.add(b)
                todo.append(b)
    assert len(done) in (12,24)
    for t in done:
        assert len({(x%2,y%2,z%2)for x,y,z in t})==5
def dims(bound):
    d=[]
    for x in range(1,5*bound,2):
        if x**3>=5*bound:break
        for y in range(x,5*bound,2):
            if x*y*y>=5*bound:break
            for z in range(y,(5*bound-1)//(x*y)+1,2):
                if x*y*z%5:continue
                if (x+1)*(y+1)*(z+1)//8<=x*y*z//5:d.append((x,y,z))
    return sorted(d,key=lambda t:t[0]*t[1]*t[2])
def search(g,d,solver='cadical195'):
    clock=perf_counter()
    grid=list(product(*(range(k)for k in d)))
    cols={p:[]for p in grid}
    options=[None]
    uses={}
    misses=[]
    for label in ('R',g):
        uses[label]=[]
        for t in orbit(label):
            tops=list(map(max,zip(*t)))
            for i,j,k in product(*(range(x-y)for x,y in zip(d,tops))):
                perm=tuple((x+i,y+j,z+k)for x,y,z in t)
                u=len(options)
                for p in perm:cols[p].append(u)
                if not any((x|y|z)%2==0 for x,y,z in perm):misses.append(u)
                uses[label].append(u)
                options.append((label,perm))
    print(g,d,len(options)-1,'placements',flush=True)
    with Solver(name=solver)as s:
        for v in uses.values():s.add_clause(v)
        top=len(options)-1
        for p in reversed(grid):
            v=cols[p]
            s.add_clause(v)
            if len(v)<=1:continue
            h=CardEnc.atmost(v,1,top_id=top,encoding=EncType.seqcounter)
            s.append_formula(h.clauses)
            top=max(top,h.nv)
        # At most this many copies can miss the all-even parity class.
        spare=len(grid)//5-sum((x|y|z)%2==0 for x,y,z in grid)
        if spare<=2:
            s.append_formula(CardEnc.atmost(misses,spare,top_id=top,encoding=EncType.seqcounter).clauses)
        ok=s.solve()
        print(g,d,'SAT'if ok else 'UNSAT',s.accum_stats()['conflicts'],'conflicts in',round(perf_counter()-clock,2),'s',flush=True)
        if ok:
            chosen=[options[i]for i in s.get_model()if 0<i<len(options)]
            assert len(chosen)*5==len(grid) and {p for k,r in chosen for p in r}==set(grid)
            assert {k for k,r in chosen}=={'R',g}
            name='found-'+g+'R-'+'-'.join(map(str,d))+'.txt'
            Path(name).write_text(' '.join(map(str,d))+'\n'+''.join(k+' '+' '.join(','.join(map(str,p))for p in r)+'\n'for k,r in chosen))
        return ok

def check_odd():
    for g,bound in [('G',77),("G'",81)]:
        tests=dims(bound)
        assert len(tests)==(6 if bound==77 else 7)
        for d in tests:
            assert search(g,d) is False
        print('No smaller odd box for',g,'and R.')
def check_hands():
    # Both pieces are nonplanar so the shortest dimension is at least 2.
    cases=[(a,b,200//(a*b))for a in range(2,6)for b in range(a,11)
           if 200%(a*b)==0 and a*b*b<=200]
    assert len(cases)==6
    for d in cases:assert search('G',d) is False
    print("G' + R is the only relative choice of hands compatible with the 40-piece entry.")
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled')
    assert set(orbit('G')).isdisjoint(orbit("G'"))
    mode=sys.argv[1]if len(sys.argv)>1 else 'all'
    assert mode in ('all','hands','odd')
    if mode!='odd':check_hands()
    if mode!='hands':check_odd()
