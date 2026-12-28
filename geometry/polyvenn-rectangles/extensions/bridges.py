"""Build rectangular ESO-polyVenns by joining at a side.

The supporting note uses the same zero-based indexing as this file.
A join is a list of triples (centre, direction, group). The first bit
listed in each group is the one that also occurs in the adjacent cell.
There are no arrays of exponential size in the composition routines.
Manas Agarwal with OpenAI Codex. MIT license.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from rectangles import ALPHABET, CAP, make_block, seed, tile

STRINGS = {
    3: ('01532647','05431627','75421603','27461503','07264513'),
    4: ('08CDF51973624ABE','08E3BD7C61524A9F','FD71BE3860524A9C',
        '237198BA60DECF54','0361982AECD7FB54'),
    5: ('0OC37F6U5GIKMEQ8T41AB9DNLPVR2HSJ','0OS7495RLGIMQEUNTKBA31CJD86P2HFV',
        'VTSJ485R7IAMOGKN9UB031EQDC6P2HFL','2VBRC8SO5IE79HGN1UD43KMQ0A6TJPFL',
        '0UBQKGSODTF98H1J3RPLNM6I2A4CVE75')
}
COLUMNS = {k:tuple(tuple(map(ALPHABET.index,s)) for s in v) for k,v in STRINGS.items()}

def bits(m):
    while m:
        b=m&-m
        yield b.bit_length()-1
        m^=b

def find_join(edge,n):
    """Find a sufficient placement. Failure says nothing about existence."""
    # A short part of a long edge usually suffices.
    if len(edge)>180:
        return find_join(edge[:180],n)
    candidates=[]
    for j in range(2,len(edge)-2):
        for d in (1,-1):
            a=edge[j]
            b=a&edge[j+d]
            if b and a.bit_count()>=3:candidates.append((a,b,j,d))
    placements=[[r for r in candidates if r[0]>>i&1] for i in range(n)]
    if not all(placements):return None
    def options(mask,first):
        x=min(bits(mask),key=lambda k:len(placements[k]))
        seen=set()
        pool=candidates if first else placements[x]
        for a,b,j,d in sorted(pool,key=lambda r:-(r[0]&mask).bit_count()):
            if first and not 3<=j<len(edge)-3:continue
            b&=mask
            if not b:continue
            for r in (3,4,5):
                if 0<mask.bit_count()-r<3:continue
                for group in combinations(bits(a&mask),r):
                    if not first and x not in group:continue
                    take=sum(1<<t for t in group)
                    if take in seen or not b&take:continue
                    seen.add(take)
                    k=next(bits(b&take))
                    yield take,(j,d,(k,)+tuple(t for t in group if t!=k))
    @lru_cache(None)
    def rec(mask):
        if not mask:return ()
        for take,t in options(mask,mask==(1<<n)-1):
            v=rec(mask^take)
            if v is not None:return (t,)+v
    return rec((1<<n)-1)

def test_join(length,value,n,groups):
    """Check using only the indicated cells, independently of find_join."""
    assert groups
    used=[]
    for i,(j,d,g) in enumerate(groups):
        padding=2 if i else 3
        assert padding<=j<length-padding and d in (-1,1)
        assert 3<=len(g)<=5 and all(value(j)>>k&1 for k in g)
        assert value(j+d)>>g[0]&1
        used.extend(g)
    assert sorted(used)==list(range(n))

def fresh(g):
    # Local bit 1 designates the set that reaches the extra cell.
    return (g[1],g[0])+g[2:]

def col(x,j,d):
    return max(0,min(4,2+d*(x-j)))

def block(groups):
    """An implicit product of small blocks. Return its cell function,
    the row of the full word in column 0, and joins on the bottom."""
    q=sum(len(g)for j,d,g in groups)
    layers=[]
    full=0
    for j,d,g in groups:
        n=len(g)
        words=COLUMNS[n]
        order=fresh(g)
        values=[sum(((v>>i)&1)<<b for i,b in enumerate(order))for v in range(1<<n)]
        q-=n
        m=(1<<n)-1
        layers.append((j,d,words,values,q,m))
        r=words[col(0,j,d)].index(m)
        full=(full<<n)+(m-r if full&1 else r)
    def value(y,x):
        out=0
        for j,d,words,values,shift,m in layers:
            place=y>>shift
            digit=place&m
            if place&(m+1):digit=m-digit
            out|=values[words[col(x,j,d)][digit]]
        return out
    j,d,g=groups[0]
    v=COLUMNS[len(g)][2][-1]
    b=fresh(g)[next(bits(v))]
    next_first=(j-d,d,(b,)+tuple(i for i in g if i!=b))
    return value,full,(next_first,)+groups[1:]

@dataclass(frozen=True)
class Diagram:
    n:int
    w:int
    h:int
    at:object
    bottom:tuple=()
    left:tuple=()

    def __post_init__(self):
        assert self.w*self.h==(1<<self.n)-1
        if self.bottom:test_join(self.w,lambda x:self.at(self.h-1,x),self.n,self.bottom)
        if self.left:test_join(self.h,lambda y:self.at(y,0),self.n,self.left)

    def turn(self):
        # Reflect in the diagonal joining the bottom left and top right.
        def backwards(gs,length):
            return tuple((length-1-j,-d,g)for j,d,g in gs)
        return Diagram(self.n,self.h,self.w,lambda y,x:self.at(self.h-1-x,self.w-1-y),
                       backwards(self.left,self.h),backwards(self.bottom,self.w))

    def array(self):
        return [[self.at(y,x) for x in range(self.w)] for y in range(self.h)]

def edge_groups(old,q,h,full,assignments):
    """Transport groups on the left edge. Each new group includes an old bit."""
    out=[]
    nxt=0
    for r,oldgroup,take in assignments:
        new=tuple(range(nxt,nxt+take))
        nxt+=take
        oldbits=tuple(i+q for i in oldgroup)
        size=len(new)+len(oldbits)
        assert 3<=size<=5*len(oldbits)
        count=(size+4)//5
        small,extra=divmod(size,count)
        assert 3<=small and small+(extra!=0)<=5
        tail=oldbits[count:]+new
        u=(1<<q)-1-full if r%2 else full
        pos=h+(r<<q)+u
        d=1 if u+1<1<<q else -1
        for k in range(count):
            t=small+(k<extra)-1
            g=(oldbits[k],)+tail[:t]
            tail=tail[t:]
            out.append((pos,d,g))
        assert not tail
    assert nxt==q
    return tuple(out)

def inflate_with(old,q,h,cap,value,full):
    def lookup(y,x):
        if y<h:return cap(y,x)
        r,t=divmod(y-h,1<<q)
        if r%2:t=(1<<q)-1-t
        return (old.at(r,x)<<q)|value(t,x)
    return lookup

def grow(old,cap):
    """Add cap.n bits of the same width. No array of the result is needed."""
    assert old.w==cap.w and cap.bottom
    q=cap.n
    value,full,last=block(cap.bottom)
    bottom=left=()
    if old.bottom:
        shifted=tuple((j,d,tuple(i+q for i in g))for j,d,g in old.bottom)
        bottom=shifted+last
    if old.left and old.n>=q:
        need=q
        assignments=[]
        for j,d,g in old.left:
            take=min(need,len(g))
            assignments.append((j,g,take))
            need-=take
        left=edge_groups(old,q,cap.h,full,assignments)
    lookup=inflate_with(old,q,cap.h,cap.at,value,full)
    return Diagram(old.n+q,old.w,(old.h<<q)+cap.h,lookup,bottom,left)

def repeat(diagram,multiple):
    assert multiple>=1
    ans=diagram
    for _ in range(multiple-1):ans=grow(ans,diagram)
    return ans
