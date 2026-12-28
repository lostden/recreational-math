"""Check all maximal pentaedge covers, using graph isomorphism and edge deletion."""
from graphs import *
from functools import lru_cache
import sys

def canon(es):
    adj=defaultdict(set)
    for x,y in es:
        adj[x].add(y);adj[y].add(x)
    def rec(groups):
        # Refine by degrees into each part, then individualize a vertex
        # of the smallest non-singleton part and take the least encoding.
        while True:
            nextg=[]
            for X in groups:
                split=defaultdict(set)
                for x in X:split[tuple(len(adj[x]&Y)for Y in groups)].add(x)
                for key in sorted(split):nextg.append(split[key])
            if len(groups)==len(nextg):break
            groups=nextg
        if len(groups)==len(adj):
            ids={next(iter(X)):j for j,X in enumerate(groups)}
            return tuple(sorted(edge(ids[a],ids[b])for a,b in es))
        _,i=min((len(X),i) for i,X in enumerate(groups)if len(X)>1)
        X=groups[i]
        return min(rec(groups[:i]+[{v},X-{v}]+groups[i+1:])for v in X)
    return rec([set(adj)])

def read(g):
    rows=Path(g).read_text().splitlines()
    found={}
    for s in rows:
        if not s.startswith("graph "):continue
        _,n,*edges=s.split()
        e=[edge(*map(int,x.split(','))) for x in edges]
        assert len(e)==len(set(e))==int(n) and connected(e)
        found.setdefault(canon(e),e)
    return found

@lru_cache(None)
def templates():
    return {iso(g):chr(65+i) for i,g in enumerate(classes().values())}

def certify(es):
    assert len(es)==26 and connected(es)
    forms=templates()
    loc=defaultdict(list)
    for g in combinations(es,5):
        if connected(g):
            tt=iso(g)
            loc[forms[tt]].append(set(g))
    assert set(loc)==set(forms.values())
    lost={e:sorted(t for t,views in loc.items()if all(e in g for g in views))for e in es}
    assert all(lost.values()),lost
    return lost, {t:len(v)for t,v in sorted(loc.items())}

if __name__=='__main__':
    ans=read(sys.argv[1])
    assert ans
    print('Nonisomorphic:',Counter(map(len,ans)),flush=True)
    for j,key in enumerate(sorted(ans)):
        e=ans[key]
        lost,freq=certify(e)
        if j<3:print(j,sorted(e),freq,len({t for a in lost.values()for t in a}),flush=True)
    if '--save' in sys.argv:
        with open('pentaedges.txt','w',newline='\n')as f:
            for key in sorted(ans):
                e=ans[key]
                print('graph',len(e),*(f'{a},{b}'for a,b in e),file=f)
    print('All 26 single-edge deletions checked for every graph.')
