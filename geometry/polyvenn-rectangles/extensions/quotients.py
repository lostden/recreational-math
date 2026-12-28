"""A second family obtained by turning a long rectangle on its side.

quotient(sign,p,n) gives a cap of width (2**n-1)/(2**p+sign).
For sign = -1 take a multiple n of p from 3p on.
For sign = +1 take a multiple n of 2p from 4p on.
When n = 2p, use original(-sign,p,n) for the same dimensions.
"""
from bridges import (Diagram, bits, CAP, tile, edge_groups, inflate_with, find_join)
from rectangles import parts, remap

THREE = (
    (4,36,32),(20,53,16),(12,45,21),(34,44,25),(6,46,31),(37,43,29),
    (8,59,60),(23,27,54),(7,13,52),(3,14,62),(5,30,56),(11,15,57),
    (61,39,48),(28,63,22),(55,47,38),(49,10,42),(17,26,50),(9,58,40),
    (41,51,24),(33,19,1),(35,18,2)
)

def basic(p,y,x,modified=False):
    """One cell of the Bultena–Klimesh–Ruskey seed. The optional
    modification trades a row segment and a column segment."""
    s=1<<(p-1)
    y+=1
    swap=modified and ((y==s+1 and x<s) or (x==s+1 and y>=s))
    if x==2*s:x,y=y,0
    word=(x//s)+2*(y//s)
    for k in range(p-2,-1,-1):
        a,b=(x>>k)&1,(y>>k)&1
        if x<s and y>=s:a,b=1-b,a
        elif x>=s and y<s:a,b=b,1-a
        elif x>=s and y>=s:a,b=1-a,1-b
        word=word*4+a+2*b
    return word^(s*s if swap else 0)

def old_block(q,left,mid,plus):
    """Evaluate the earlier block algorithm without expanding the array."""
    layers=[]
    shift=q
    for t in parts(q):
        shift-=t
        layers.append((shift,t,tile(t)))
    def column(t,x):
        if x<left:return int(t==3 and x>0)
        return -2 if x<left+mid else -1
    def raw(y,x):
        val=0
        for k,t,a in layers:
            m=(1<<t)-1
            r=y>>k
            digit=(r&m)^(m if r&(m+1) else 0)
            val=(val<<t)|a[digit][column(t,x)]
        return val
    X=raw(0,0)
    Y=raw(0,left+mid)
    assert not X&Y and Y
    if plus:
        dest=dict(list(zip(bits(X),range(0,q,2)))+list(zip(bits(Y),range(1,q,2))))
        assert len(dest)==X.bit_count()+Y.bit_count()
    else:
        dest={next(bits(((1<<q)-1)^X^Y)):0,next(bits(Y)):1}
    unused=iter(sorted(set(range(q))-set(dest.values())))
    perm=[dest[i] if i in dest else next(unused) for i in range(q)]
    full=0
    for k,t,a in layers:
        m=(1<<t)-1
        r=next(i for i,row in enumerate(a) if row[0]==m)
        full=(full<<t)+(m-r if full&1 else r)
    return lambda y,x:remap(raw(y,x),perm),full

def old_step(sign,p):
    """Return q, cap height, cap function, block function, full index."""
    if p==2 and sign<0:
        a=tile(4)
        return 4,5,lambda y,x:CAP[y][x],lambda y,x:a[y][x],next(i for i,r in enumerate(a)if r[0]==15)
    w=(1<<p)+sign
    if sign>0:
        q=2*p
        return q,w-2,lambda y,x:basic(p,y,x),*old_block(q,(1<<(p-1))-1,2,True)
    def roof(y,x):
        if x<3:return (1,3,7)[x]
        if x==w-1:return 2
        return x+1 if x<6 else x+2
    return p,1,roof,*old_block(p,2,w-3,False)

def original(sign,p,n):
    assert p>=2 and sign in (-1,1)
    w=(1<<p)+sign
    assert n>=2*p and ((1<<n)-1)%w==0
    if p==2 and sign<0:
        start=[[1,3,2]] if n%4==2 else CAP
        a=Diagram(2 if len(start)==1 else 4,3,len(start),lambda y,x:start[y][x])
    elif sign>0:
        a=Diagram(2*p,w,w-2,lambda y,x:basic(p,y,x))
    else:
        a=Diagram(2*p,w,w+2,lambda y,x:basic(p,x,y))
    q,h,roof,word,full=old_step(sign,p)
    while a.n<n:
        a=Diagram(a.n+q,w,(a.h<<q)+h,inflate_with(a,q,h,roof,word,full))
    assert a.n==n
    return a

def quotient(sign,p,n):
    """Make a seed with the long side exposed. Turn it to use as a cap."""
    assert sign in (-1,1) and p>=2 and n>2*p
    w=(1<<p)+sign
    assert ((1<<n)-1)%w==0
    q,h,roof,word,full=old_step(sign,p)
    s=1<<(p-1)
    jobs=()
    if p==2 and sign<0 and n%4==2:
        edge=find_join([r[0] for r in THREE],6)
        a=Diagram(6,3,21,lambda y,x:THREE[y][x],left=edge)
    elif p==2 and sign<0:
        a=Diagram(4,3,5,lambda y,x:CAP[y][2-x])
        jobs=[(1,(2,3),2),(3,(0,1),2)]
    elif p==2:
        a=Diagram(4,5,3,lambda y,x:CAP[4-x][y])
        jobs=[(1,(0,1,2,3),4)]
    elif sign<0:
        a=Diagram(2*p,w,w+2,lambda y,x:basic(p,w-1-x,y))
        jobs=[(s-1,tuple(range(1,2*p,2)),p),(s,tuple(range(0,2*p,2)),0)]
    else:
        a=Diagram(2*p,w,w-2,lambda y,x:basic(p,y,x,True))
        jobs=[(s-2,tuple(range(1,2*p-2,2)),1),
              (s-1,tuple(range(0,2*p-2,2))+(2*p-1,),2*p-3),
              (s,(2*p-2,),2)]
    while a.n<n:
        if not jobs:
            jobs=[]
            need=q
            for j,d,g in a.left:
                k=min(need,len(g))
                jobs.append((j,g,k))
                need-=k
        edge=edge_groups(a,q,h,full,jobs)
        a=Diagram(a.n+q,w,(a.h<<q)+h,inflate_with(a,q,h,roof,word,full),left=edge)
        jobs=()
    assert a.n==n and a.left
    return a.turn()
