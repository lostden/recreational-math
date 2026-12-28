"""Exhaust square-symmetric bases, including those with holes."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product,permutations,combinations
from pathlib import Path
import sys,time

def read_type(k):
    for line in (Path(__file__).resolve().parent/'pentacubes.txt').read_text().splitlines():
        tag,b,*xyz=line.split()
        if tag==k:
            assert not k.endswith('m')
            return tuple(tuple(map(int,xyz[i:i+3]))for i in range(0,15,3))
    raise ValueError(k)
def turn(t):
    a,b,c=t;return b,-a,c
def tilt(t):
    a,b,c=t;return c,b,-a
def shift(t,p):
    a,b,c=p
    return tuple((x-a,y-b,z-c)for x,y,z in t)
def norm(t):
    s=tuple(sorted(t));return shift(s,s[0])
def poses(tile):
    seen=set()
    queue=[norm(tile)]
    for t in queue:
        if t not in seen:
            seen.add(t)
            for f in (turn,tilt):queue.append(norm(map(f,t)))
    return sorted(seen)
def pair(x,y):return max(abs(x),abs(y)),min(abs(x),abs(y))
O=(0,0)
@lru_cache(None)
def cells(v):
    a,b=v
    return frozenset((r*i,s*j) for i,j in ((a,b),(b,a)) for r,s in product((-1,1),repeat=2))
@lru_cache(None)
def near(v):
    a,b=v
    return tuple(sorted(set((pair(a+1,b),pair(a-1,b),pair(a,b+1),pair(a,b-1)))))
def expand(S):return {p for v in S for p in cells(v)}
def bases(area):
    # Include a frontier orbit, or rule it out in all subsequent branches.
    banned=set()
    chosen={O}
    def walk(room,edge):
        if not room:
            yield tuple(sorted(chosen))
            return
        for i,p in enumerate(edge):
            size=len(cells(p))
            if size<=room:
                chosen.add(p)
                fresh=[q for q in near(p)if q not in chosen and q not in banned and q not in edge]
                yield from walk(room-size,edge[i+1:]+fresh)
                chosen.remove(p)
            banned.add(p)
        for p in edge:banned.remove(p)
    yield from walk(area-1,[(1,0)])
def dimensions(lower,upper,flat):
    for h in range(1 if flat else 3,5*upper+1,2):
        for m in range(1 if flat else 5,(5*upper)//h+1,4):
            if h*m%5==0 and h*m>=5*lower:yield m,h
def shade(p):return tuple(x%2 for x in p)
@lru_cache(None)
def sizes(v,h):
    tot=[0]*8
    for x,y in cells(v):
        a=4*(x%2)+2*(y%2)
        tot[a]+=(h+1)//2
        tot[a+1]+=h//2
    return tot
def coords(S,h):
    return {(x,y,z)for x,y in expand(S) for z in range(h)}
def transform(a,b,c):return b,-a,c
def flip(a,b,c):return b,a,-c
def equivalent(t):
    s=t
    for _ in range(4):
        yield s
        yield tuple(sorted(flip(*q)for q in s))
        s=tuple(sorted(transform(*q)for q in s))
def placements(S,h,ways):
    u=coords(S,h)
    center=(0,0,h//2)
    rows=[]
    for p in sorted(u):
        for t in ways:
            b=shift(t,(-p[0],-p[1],-p[2]))
            if center in b and shift(b,center)!=min(equivalent(shift(b,center))):continue
            if all(c in u for c in b):rows.append(b)
    return u,rows
def exact(u,rows,cap):
    from pysat.solvers import Solver
    cover={p:[]for p in sorted(u)}
    for i,t in enumerate(rows,1):
        for p in t:cover[p].append(i)
    if any(not c for c in cover.values()):return False,0
    with Solver(name='cadical195')as q:
        for t in cover.values():
            q.add_clause(t)
            for i,j in combinations(t,2):q.add_clause([-i,-j])
        if cap:
            q.conf_budget(cap)
            g=q.solve_limited()
        else:g=q.solve()
        if g:return [rows[i-1]for i in q.get_model()if i>0],q.accum_stats()['conflicts']
        return g,q.accum_stats()['conflicts']
class Search:
    def __init__(self,k):
        self.k=k
        self.ways=poses(read_type(k))
        self.relative={shift(t,p) for t in self.ways for p in t}
        self.maxshade=max(Counter(map(shade,self.ways[0])).values())
        self.imbalance=abs(sum((-1)**sum(p)for p in self.ways[0]))
        self.flat=any(max(p[2]for p in t)==min(p[2]for p in t)for t in self.ways)
    @lru_cache(None)
    def support(self,x,y,z,h):
        small=set()
        for t in self.relative:
            if all(0<=z+r<h for p,q,r in t):
                req=frozenset(pair(x+p,y+q)for p,q,r in t)-{(x,y),O}
                small.add(req)
        return tuple(s for s in small if not any(q<s for q in small))
    def test(self,S,h,n):
        pick=frozenset(S)
        for x,y in reversed(S):
            for z in range(min(3,h//2+1)):
                if not any(a<=pick for a in self.support(x,y,z,h)):return 'local'
        a=[sum(row)for row in zip(*(sizes(v,h)for v in S))]
        if max(a)>self.maxshade*n:return 'shade'
        d=abs(sum(z if bin(i).count('1')%2==0 else -z for i,z in enumerate(a)))
        if d>self.imbalance*n or d%self.imbalance:return 'color'
        return ''
    def run(self,lo,hi,cap=0):
        start=time.monotonic()
        for m,h in dimensions(lo,hi,self.flat):
            stats=Counter();n=m*h//5
            for S in bases(m):
                stats['total']+=1
                why=self.test(S,h,n)
                if why:
                    stats[why]+=1
                    continue
                stats['exact']+=1
                u,rows=placements(S,h,self.ways)
                assert len(u)==m*h
                sol,c=exact(u,rows,cap)
                stats['conflicts']+=c
                if sol is None:
                    print('incomplete',self.k,h,n,*('%s,%s'%v for v in S),flush=True)
                    stats['limited']+=1
                if sol:
                    file=Path(f'got-{self.k}-{h}-{n}.txt')
                    file.write_text('cake '+self.k+' '+str(h)+' '+str(n)+'\n'+''.join(' '.join(','.join(map(str,p))for p in r)+'\n'for r in sol))
                    print('YES',file,flush=True)
                    return
            print('case',self.k,n,'area',m,'height',h,*[i+'='+str(stats[i])for i in ['total','local','shade','color','exact','conflicts','limited']],'sec',round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    if sys.argv[1:2]==['count']:
        for m in range(5,78,4):
            print(m,sum(1 for s in bases(m)),flush=True)
    else:
        Search(sys.argv[1] if len(sys.argv)>1 else 'P20').run(*map(int,sys.argv[2:] or ['1','43']))
