"""Cube graph symmetries and the possible four-cycle pieces."""
from graphs import *

def autos(es):
    g=defaultdict(set)
    for x,y in es:g[x].add(y);g[y].add(x)
    h=sorted(g)
    def rec(f):
        if len(f)==len(h):
            yield [es.index(edge(f[x],f[y])) for x,y in es]
            return
        u=max((x for x in h if x not in f),key=lambda x:(len(set(f)&g[x]),len(g[x])))
        for v in h:
            if v in f.values() or len(g[u])!=len(g[v]):continue
            if all((x in g[u])==(y in g[v])for x,y in f.items()):
                f[u]=v
                yield from rec(f)
                del f[u]
    yield from rec({})

def components(m,c):
    g={j:set() for j in range(60)if not (m>>j&1)}
    for a in c:
        t=next((i for i,x in enumerate(a)if x not in g),0)
        gap=[]
        for x in a[t:]+a[:t]:
            if x not in g:gap=[]
            else:
                if gap:g[x].add(gap[-1]);g[gap[-1]].add(x)
                gap.append(x)
    seen=set()
    result=[]
    for x in g:
        if x in seen:continue
        q=[x]
        seen.add(x)
        for y in q:
            for z in g[y]-seen:
                seen.add(z);q.append(z)
        result.append(len(q))
    return tuple(sorted(result))

def image(mask,perm):
    return sum(1<<perm[j]for j in indices(mask))

if __name__=='__main__':
    a=list(autos(cube()))
    print(len(a))
    cycles={frozenset(ring) for ring in rings()}
    for p in a:
        for ring in rings():
            mapped=[p[i]for i in ring]
            q=next(t for t in rings()if set(t)==set(mapped))
            k=mapped.index(q[0]);b=mapped[k:]+mapped[:k]
            assert b in (q,[q[0],*q[:0:-1]])
    H=[]
    with open('p24.dat')as f:
        n=int(f.readline())
        for _ in range(n):
            m,t,v=map(int,f.readline().split())
            if t==7:H.append(m)
    rots=rings()
    D={m:components(m,rots)for m in H}
    A=[m for m,r in D.items()if all(x%5==0 for x in r)]
    reps={m for m in A if m==min(image(m,p)for p in a)}
    print(len(A),len(reps),Counter(D[m]for m in A))
    print(Counter(sum(image(m,p)==m for p in a)for m in A))
    print(sorted(reps))
    with open("representatives.dat","w",newline="\n")as f:
        for m in sorted(reps):
            orbit={image(m,p)for p in a}
            assert orbit<=set(A)
            print(m,len(orbit),file=f)
