"""An independent model for the one remaining smaller odd box."""
from collections import Counter,defaultdict
from itertools import product,combinations
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from check import orientations

def solve():
    cells=list(product(range(5),range(9),range(11)))
    def color(q):
        return tuple(i%2 for i in q)
    def reverse(u):
        return tuple(1-i for i in u)
    hist=Counter(map(color,cells))
    by_piece=defaultdict(list)
    by_L=defaultdict(list)
    by_cell={p:[] for p in cells}
    j=0
    for k in 'AG':
        for t in sorted(set(orientations(k))):
            sizes=[size-max(axis) for size,axis in zip((5,9,11),zip(*t))]
            for delta in product(*map(range,sizes)):
                u=[tuple(i+r for i,r in zip(p,delta)) for p in t]
                colors=set(map(color,u))
                single,=[s for s in colors if reverse(s) not in colors]
                if hist[single]<=hist[reverse(single)]:continue
                j+=1
                by_piece[k].append(j)
                even=tuple(p for p in u if p[0]%2==0)
                assert len(even)==3
                by_L[even].append(j)
                for p in u:
                    if p[0]%2:by_cell[p].append(j)
    print(j,'placements in',len(by_L),'groups')
    assert (j,len(by_L))==(3936,960)
    pool=IDPool(start_from=j+1)
    with Solver(name='cadical195')as s:
        def unique(xs):
            if len(xs)>22:
                s.append_formula(CardEnc.atmost(xs,1,vpool=pool,encoding=EncType.seqcounter).clauses)
            else:
                for a,b in combinations(xs,2):s.add_clause([-a,-b])
        for part,options in by_L.items():
            selected=pool.id(part)
            for p in part:by_cell[p].append(selected)
            for var in options:s.add_clause([-var,selected])
            s.add_clause([-selected]+options)
            unique(options)
        for k in 'AG':s.add_clause(by_piece[k])
        for p in sorted(cells,key=lambda q:q[0]%2):
            s.add_clause(by_cell[p])
            unique(by_cell[p])
        result=s.solve()
        assert result is False
        print('5 x 9 x 11 excluded by grouping placements by their L trominoes.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    solve()
