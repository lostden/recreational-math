"""Odd boxes for A and G. Pure arithmetic for the size filter and a direct
SAT test of the 5 x 9 x 11 box. Python 3.10+ and python-sat for the SAT test.
"""
from itertools import product
from pathlib import Path
from collections import Counter
import sys
keys={'A':'000 001 010 101 110','G':'000 001 011 111 112'}
def shifts(t):
    a,b,c=map(min,zip(*t))
    return tuple(sorted((x-a,y-b,z-c)for x,y,z in t))
def turns(k):
    start=tuple(tuple(map(int,u))for u in keys[k].split())
    done={start};waiting=[start]
    for t in waiting:
        for u in [shifts([(x,-z,y)for x,y,z in t]),shifts([(-y,x,z)for x,y,z in t])]:
            if u not in done:done.add(u);waiting.append(u)
    assert len(done)==(12 if k=='G'else 24)
    return waiting
def shade(p):
    x,y,z=p
    return (x%2)*4+(y%2)*2+z%2
def pivot(t):
    pts={shade(p):p for p in t}
    assert len(pts)==5
    one,=[q for j,q in pts.items()if 7-j not in pts]
    return one
def histogram(d):
    a,b,c=d
    first=[(b*c+a*c+a*b+1)//4,(b*c+a*c-a*b-1)//4,
           (b*c-a*c+a*b-1)//4,(b*c-a*c-a*b+1)//4]
    return first
def levels():
    for k in keys:
        for t in turns(k):
            q=pivot(t)
            H=Counter(x-q[0]for x,y,z in t)
            assert H[0]==3 and set(H)<={-1,0,1}
            if k=='A':assert H[-1]*H[1]==0
            L=[(y,z)for x,y,z in t if x==q[0]]
            assert all(max(r)-min(r)==1 for r in zip(*L))
def smaller(n,only_a=False):
    left=[];tested=0
    for a in range(1,5*n,2):
        for b in range(a,5*n//a+1,2):
            for c in range(b,(5*n-1)//(a*b)+1,2):
                if a*b*c%5:continue
                tested+=1
                m=a*b*c//5
                h=histogram((a,b,c))
                assert sum(h)==b*c and sum(map(abs,h))==max(b*c,(a*b+a*c+b*c-1)//2)
                if sum(map(abs,h))>m:continue
                if a==5 and (only_a or b*c%3):continue
                left.append((a,b,c))
    print(tested,'dimension triples below',n,'leave',left)
    return left
def check_case(b=9,c=11,name='cadical195'):
    from pysat.solvers import Solver
    from pysat.card import CardEnc,EncType
    d=(5,b,c)
    v=histogram(d)
    assert sum(v)==b*c and min(v)>=0
    cols={p:[]for p in product(*map(range,d))}
    by={k:[]for k in keys};rows=[None]
    modes={}
    for k in 'GA':
        for u in turns(k):
            a1,b1,c1=map(max,zip(*u))
            for dx,dy,dz in product(range(5-a1),range(b-b1),range(c-c1)):
                t=tuple((x+dx,y+dy,z+dz)for x,y,z in u)
                code=shade(pivot(t))
                if code>=4 or v[code]==0:continue
                ix=len(rows);rows.append((k,t))
                by[k].append(ix)
                for p in t:cols[p].append(ix)
    print(d,len(rows)-1,'placements',flush=True)
    with Solver(name=name)as solver:
        for k,r in by.items():solver.add_clause(r)
        top=len(rows)-1
        for p in sorted(cols, key=lambda u:u[::-1]):
            r=cols[p]
            solver.add_clause(r)
            if len(r)>1:
                am=CardEnc.atmost(r,1,top_id=top,encoding=EncType.seqcounter)
                solver.append_formula(am.clauses)
                top=max(top,am.nv)
        ok=solver.solve()
        print('SAT'if ok else 'UNSAT',solver.accum_stats()['conflicts'],'conflicts',flush=True)
        return ok
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions.')
    levels()
    assert smaller(117)==[(5,9,11)]
    assert smaller(147,True)==[]
    if '--quick'not in sys.argv:assert check_case() is False
