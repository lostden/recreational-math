"""Local check for prime islands on a Hilbert curve. Manas Agarwal with OpenAI Codex.
Python 3.10+, standard library only. All coordinates use a lower-left origin.
The function below reads (x,y) and returns the Hilbert index, starting at 0.
The two large searches are separate programs. No search log is needed here.
"""
from functools import lru_cache
from math import isqrt
from collections import deque

def distance(n,x,y):
    d=0
    # Start at the largest quadrant and work down to a single square.
    for j in reversed(range(n)):
        b=1<<j
        u,v=int(x>=b),int(y>=b)
        d+=((3*u)^v)*b*b
        x%=b
        y%=b
        if not v:
            if u:
                x,y=b-1-x,b-1-y
            x,y=y,x
    return d

@lru_cache(None)
def divisor(k):
    if k<2:
        return 1
    if k%2==0:
        return 0 if k==2 else 2
    for p in range(3,isqrt(k)+1,2):
        if not k%p:
            return p
    return 0

def component(n,f,x,y):
    side=1<<n
    island={}
    border={}
    queue=deque([(x,y)])
    while queue:
        a,b=queue.popleft()
        if (a,b) in island or (a,b) in border:
            continue
        if not (0<=a<side and 0<=b<side):
            continue
        label=f+2*distance(n,a,b)
        factor=divisor(label)
        if factor:
            assert label<2 or (1<factor<label and label%factor==0)
            border[a,b]=(label,factor)
            continue
        island[a,b]=label
        queue.extend(((a-1,b),(a+1,b),(a,b-1),(a,b+1)))
    return island,border

# order, starting odd label, x, y, size, smallest label
examples=[
    (17,1,125051,95295,12,23683151201),
    (8,147,63,55,14,5651),
    (8,3933,122,66,16,23021),
    (6,36795,30,14,16,37643),
    (21,1,59477,1178476,13,2224832843459),
    (21,1,650910,1317000,13,4088711108473),
    (21,1,1119717,1497392,13,4930168464227)
]

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    for n,f,x,y,k,low in examples:
        island,border=component(n,f,x,y)
        assert len(island)==len(set(island.values()))==k and min(island.values())==low
        print('Order',n,'start',f,'size',k,'exterior neighbors',len(border))
        for a,b in sorted(island,key=island.get):
            print(a,b,island[a,b])
    print('All examples passed.')
