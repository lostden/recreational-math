"""Magic heptominoes. Manas Agarwal with OpenAI Codex, December 2026.

Run with Python 3.10 or later. No files or extra modules are needed.
Each output record is an example and the count of all successful labelings
on that fixed orientation. A slash starts a new row. A dot is an empty cell.
"""
from itertools import permutations
from collections import Counter

def representative(points):
    views=[]
    for u in (-1,1):
        for v in (-1,1):
            for transpose in (False,True):
                image=[(u*y,v*x) if transpose else (u*x,v*y) for x,y in points]
                a=min(x for x,y in image)
                b=min(y for x,y in image)
                views.append(tuple(sorted((x-a,y-b) for x,y in image)))
    return min(views)

def polyominoes(n):
    shapes={((0,0),)}
    for k in range(1,n):
        larger=set()
        for shape in shapes:
            for x,y in shape:
                for t in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if t not in shape:
                        larger.add(representative(shape+(t,)))
        shapes=larger
    return sorted(shapes)

def lines(shape):
    result=[]
    for dx,dy in ((1,0),(0,1)):
        for x,y in shape:
            if (x-dx,y-dy) in shape:
                continue
            r=[]
            while (x,y) in shape:
                r.append(shape.index((x,y)))
                x,y=x+dx,y+dy
            if len(r)>1:
                result.append(tuple(r))
    return result

def grid(shape,labels=None):
    if labels is None:
        labels='#'*len(shape)
    a=dict(zip(shape,map(str,labels)))
    w=max(x for x,y in shape)+1
    h=max(y for x,y in shape)+1
    return '/'.join(''.join(a.get((x,y),'.') for x in range(w)) for y in range(h))

def classify(shape):
    runs=lines(shape)
    magic=consecutive=0
    equal_example=interval_example='-'
    for digits in permutations(range(1,len(shape)+1)):
        sums=sorted(sum(digits[i] for i in run) for run in runs)
        if sums[0]==sums[-1]:
            magic+=1
            if magic==1:
                equal_example=grid(shape,digits)
        if sums==list(range(sums[0],sums[0]+len(sums))):
            consecutive+=1
            if consecutive==1:
                interval_example=grid(shape,digits)
    return magic,consecutive,grid(shape),equal_example,interval_example

if __name__=='__main__':
    import sys
    census=Counter()
    print("number,magic_count,consecutive_count,shape,magic_example,consecutive_example")
    for k,s in enumerate(polyominoes(7),1):
        m,c,a,b,d=classify(s)
        census[bool(m),bool(c)]+=1
        print(k,m,c,a,b,d,sep=',')
    print("Both",census[True,True],"magic only",census[True,False],
          "consecutive only",census[False,True],"neither",census[False,False],
          file=sys.stderr)
    if census!=Counter({(True,True):34,(False,True):54,(False,False):20}):
        raise ValueError("Unexpected result")
