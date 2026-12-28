"""Expand the unordered boards, check each diagram and count equivalence classes."""
from check6 import verify
from collections import Counter
import sys

def variants(w):
    # The empty cell must end in the upper right corner.
    assert w[31]==0
    states=[[(0,w[63])]]
    for j in range(30,-1,-1):
        x,y=w[j],w[j+32]
        children=[]
        for h in states:
            a,b=h[-1]
            for u,v in ((x,y),(y,x)):
                if ((a^b)&(u^v)&(a^u))==0:
                    children.append(h+[(u,v)])
        states=children
    for h in states:
        yield [r[k] for k in range(2) for r in reversed(h)]

def count(filename):
    seen=set()
    dist=Counter()
    c=0
    with open(filename) as f:
        for row in f:
            w=list(map(int,row.split()))
            assert sorted(w)==list(range(64))
            for v in variants(w):
                perimeter=verify(v,False)
                code=tuple(sorted(sum(1<<j for j,a in enumerate(v) if a>>i&1)for i in range(6)))
                assert code not in seen
                seen.add(code)
                dist[perimeter.count(66)]+=1
                if dist[6]==1 and min(perimeter)==66:print('Six trees',*v,flush=True)
            c+=1
    print(c,'boards checked,',len(seen),'inequivalent diagrams.',flush=True)
    print('By number of trees',dict(sorted(dist.items())),flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    count(sys.argv[1])
