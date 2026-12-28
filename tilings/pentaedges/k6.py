"""The two additional K6 questions from the comments on Pentaedges."""
from graphs import *
from math import prod
from functools import cache
# Use integer coordinates in the same order type as a regular pentagon
# with its centre. For the triangles the inner one is a third as large.
pentagon=[(0,-10),(10,-3),(6,8),(-6,8),(-10,-3),(0,0)]
triangles=[(0,-12),(12,6),(-12,6),(0,-4),(4,2),(-4,2)]
edges=list(combinations(range(6),2))

def intersections(points):
    def left(i,j,k):
        a,b=points[i];x,y=points[j];c,d=points[k]
        return (x-a)*(d-b)-(c-a)*(y-b)
    assert all(left(*p) for p in combinations(range(6),3))
    def cross(e,f):
        a,b=e;c,d=f
        return left(a,b,c)*left(a,b,d)<0 and left(c,d,a)*left(c,d,b)<0
    return [(e,f)for e,f in combinations(edges,2) if cross(e,f)]

@cache
def groups():
    keys={s:chr(i+65) for i,s in enumerate(classes())}
    return {frozenset(g):keys[signature(g)] for g in combinations(edges,5)if connected(g)}

mapping=(0,1,2,4,5,3)
def both(g):
    v={e:g[edge(mapping[e[0]],mapping[e[1]])]for e in edges}
    pairs={tuple(sorted([v[e],v[f]])) for e,f in intersections(triangles)if v[e]!=v[f]}
    return len(pairs)==3
def solve(points,all_pairs=True,combined=False):
    crossings=intersections(points)
    fits={a:k for a,k in groups().items()if all(e not in a or f not in a for e,f in crossings)}
    ways=Counter()
    layouts={}
    for a in fits:
        if edges[0]not in a:continue
        r=sorted(set(edges)-a)
        for x in combinations(r[1:],4):
            b=frozenset([r[0],*x]);c=frozenset(r)-b
            if b not in fits or c not in fits:continue
            letters=''.join(sorted(fits[t] for t in (a,b,c)))
            if len(set(letters))!=3:continue
            g={e:fits[t]for t in(a,b,c)for e in t}
            tally=Counter(''.join(sorted((g[u],g[v]))) for u,v in crossings)
            if all_pairs and len(tally)!=3:continue
            if combined and not both(g):continue
            ways[letters]+=1
            layouts.setdefault(letters,g)
    def split(remaining):
        if not remaining:
            yield ()
        else:
            for s in sorted(ways):
                if min(remaining)in s and remaining.issuperset(s):
                    for p in split(remaining.difference(s)):yield(s,)+p
    sets=list(split(set('ABCDEFGHIJKL')))
    counts=len(crossings),len(ways),sum(ways.values()),len(sets),sum(prod(ways[s]for s in part)for part in sets)
    print('crossings, triples, single boards, partitions, unordered labelled boards:',counts,flush=True)
    if sets:
        print('Pentagon grouping also works here:',('AHK','BCE','DFG','IJL') in sets)
        print('Counts for the pentagon grouping:',[ways[t] for t in ['AHK','BCE','DFG','IJL']])
        if ('AHK','BCE','DFG','IJL') in sets:sets.sort(key=lambda x: x!=('AHK','BCE','DFG','IJL'))
        part=sets[0]
        for s in part:print(s,''.join(layouts[s][e]for e in edges))
        return [layouts[s] for s in part]

if __name__=='__main__':
    solve(pentagon,False)
    solve(pentagon)
    solve(triangles)
    solve(pentagon,True,True)
