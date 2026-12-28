"""The three pentaedge problems. Vertices are numbered starting at zero."""
from collections import Counter,defaultdict
from itertools import combinations, permutations
from pathlib import Path
import sys

def edge(a,b):
    assert a!=b
    return min(a,b),max(a,b)

def cycle(n,k=0):
    return [edge(k+i,k+(i+1)%n) for i in range(n)]

def icosahedron():
    es=cycle(5)+cycle(5,5)
    for i in range(5):
        es += [(i,10),(i+5,11),(i,i+5),(i,(i+1)%5+5)]
    return sorted(es)

def bipyramid():
    return sorted(cycle(5)+[(i,u)for i in range(5)for u in (5,6)])

def cube_faces():
    # Four side squares. The two cap centres are 8 and 9.
    # In face i, left, centre, right are 10+3i, 11+3i, 12+3i.
    faces=[]
    for i in range(4):
        a,b=i,(i+1)%4
        c,d=b+4,a+4
        l,m,r=10+3*i,11+3*i,12+3*i
        faces.extend([(a,b,m),(b,c,r),(c,d,m),(d,a,l),
                     (a,m,l),(l,m,d),(b,r,m),(m,r,c),(b,a,8),(d,c,9)])
    return faces

def cube():
    f=cube_faces()
    es=Counter(edge(a,b)for p in f for a,b in combinations(p,2))
    assert len(es)==60 and set(es.values())=={2}
    return sorted(es)

def rings():
    # Cyclic order of the incident edges at each vertex of the cube.
    es=cube()
    c={i:{} for i in range(22)}
    for f in cube_faces():
        for i,x in enumerate(f):c[x][f[(i+1)%3]]=f[(i+2)%3]
    orders=[]
    for x,adj in c.items():
        y=min(adj)
        a=[y]
        while adj[y]!=a[0]:
            y=adj[y];assert y not in a
            a.append(y)
        assert len(a)==len(adj)==sum(x in e for e in es)
        orders.append([es.index(edge(x,y))for y in a])
    return orders

def connected(es):
    vs=set(es[0])
    while True:
        old=len(vs)
        for a,b in es:
            if a in vs or b in vs:vs.update([a,b])
        if len(vs)==old:return all(x in vs for e in es for x in e)

def signature(es):
    d=Counter(x for e in es for x in e)
    return tuple(sorted(10*min(d[x],d[y])+max(d[x],d[y])for x,y in es))

def iso(es):
    d=Counter(x for e in es for x in e)
    deg=sorted(d.values())
    vs=list(d)
    return min(tuple(sorted(edge(f[x],f[y])for x,y in es))
               for vs1 in permutations(vs) if [d[x]for x in vs1]==deg
               for f in [dict(zip(vs1,range(len(vs))))])

def classes():
    groups={}
    for es in combinations(combinations(range(6),2),5):
        if not connected(es):continue
        sig=signature(es)
        a=iso(es)
        assert groups.setdefault(sig,a)==a
    assert len(groups)==len(set(groups.values()))==12
    return dict(sorted(groups.items()))

def placements(es):
    lookup={x:i for i,x in enumerate(classes())}
    neigh=[sum(1<<i for i,(x,y) in enumerate(es)if x in uv or y in uv)for uv in es]
    q={1<<i for i in range(len(es))}
    for _ in range(4):
        nextq=set()
        for mask in q:
            t=0
            v=mask
            while v:
                b=v&-v;t|=neigh[b.bit_length()-1];v^=b
            v=t&~mask
            while v:
                b=v&-v;nextq.add(mask|b);v^=b
        q=nextq
    for mask in sorted(q):
        rows=[es[j]for j in indices(mask)]
        vertices=sum(1<<v for v in {i for e in rows for i in e})
        yield mask,lookup[signature(rows)],vertices

def indices(mask):
    while mask:
        b=mask&-mask
        yield b.bit_length()-1
        mask^=b

def make():
    print('classes',len(classes()))
    for k,(s,t) in enumerate(classes().items()):print(k,''.join(chr(65+k)),s,t)
    for no,es in [(22,icosahedron()),(23,bipyramid()),(24,cube())]:
        data=list(placements(es))
        print(no,len(es),len(data),sorted(Counter(j for m,j,v in data).items()),flush=True)
        with Path(f'p{no}.dat').open('w',newline='\n')as f:
            print(len(data),file=f)
            for item in data:print(*item,file=f)
            if no==24:
                for r in rings():print(len(r),*r,file=f)
if __name__=='__main__':make()
