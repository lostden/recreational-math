"""Check maximum irreducible covers directly, by deleting one cell at a time.
No dependencies. Run with Python 3.10 or later, without -O.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter
import sys

def neighbours(p,tri):
    x,y=p
    if not tri:
        return ((x+1,y),(x,y+1),(x-1,y),(x,y-1))
    assert x%3==y%3!=0
    s=1 if x%3==1 else -1
    return ((x+s,y+s),(x-2*s,y+s),(x+s,y-2*s))

def normal(a,tri):
    q=3 if tri else 1
    u=min(x for x,y in a)//q*q
    v=min(y for x,y in a)//q*q
    return tuple(sorted((x-u,y-v)for x,y in a))

def canon(a,tri):
    ways=[]
    for _ in range(6 if tri else 4):
        ways.append(normal(a,tri))
        ways.append(normal([(y,x)for x,y in a],tri))
        a=[(-y,x+tri*y)for x,y in a]
    return min(ways)

def connected(G,tri):
    todo=[next(iter(G))]
    seen=set(todo)
    for x in todo:
        for y in neighbours(x,tri):
            if y in G and y not in seen:
                todo.append(y)
                seen.add(y)
    return len(seen)==len(G)

# Generate fixed animals from one triangle of each orientation, or a square.
def animals(size,tri):
    a={((1,1),),((2,2),)} if tri else {((0,0),)}
    for _ in range(1,size):
        a={normal((*p,w),tri)for p in a for v in p for w in neighbours(v,tri)if w not in p}
    return sorted(a)

def table(size,tri):
    out={}
    for a in animals(size,tri):
        out.setdefault(canon(a,tri),[]).append(a)
    return out

def embeddings(G,T,tri):
    # Test translations of every orientation in the whole board.
    for t,ways in T.items():
        for a in ways:
            x,y=a[0]
            for u,v in G:
                if tri and ((u-x)%3 or (v-y)%3):continue
                view=frozenset((u+i-x,v+j-y)for i,j in a)
                if view<=G:yield t,view

def check(G,T,tri):
    assert connected(G,tri)
    v=list(embeddings(G,T,tri))
    assert len(v)==len({p for t,p in v})
    assert set(T)=={t for t,p in v}
    lost={}
    for x in G:
        gone=set(T)-{t for t,p in v if x not in p}
        assert gone,("removable",x)
        lost[x]=gone
    return v,lost

def read(raw,tri):
    if tri:return frozenset(tuple(map(int,item.split(',')))for item in raw.split('/'))
    return frozenset((x,y)for y,row in enumerate(raw.split('/'))for x,c in enumerate(row)if c=='#')

def cases(p,tri):
    out={}
    for r in Path(p).read_text().splitlines():
        if not r.startswith('solution '):continue
        _,n,txt=r.split()
        a=read(txt,tri)
        assert len(a)==int(n)
        out[canon(a,tri)]=txt
    return out

if __name__=='__main__':
    tri='--tri' in sys.argv
    size=6 if tri else 5
    T=table(size,tri)
    assert len(T)==12
    data=cases(sys.argv[1],tri)
    assert data
    for a in data:check(frozenset(a),T,tri)
    print("Verified up to translation, rotation and reflection.", Counter(len(a)for a in data))
    if '--save' in sys.argv:
        dest=Path(sys.argv[sys.argv.index('--save')+1])
        with dest.open('w',newline='\n')as f:
            for a in sorted(data):print('solution',len(a),data[a],file=f)
