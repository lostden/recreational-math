"""Read the compressed diagrams. Each of n bit planes is written low bit first."""
from pathlib import Path
from functools import lru_cache
from math import isqrt
from array import array
import lzma
from bridges import Diagram,find_join

HOME=Path(__file__).resolve().parent
def read_diagram(n,w,file=None):
    file=file or HOME/'seeds'/f'{n}-{w}.bits.xz'
    area=(1<<n)-1
    assert area%w==0
    h=area//w
    stride=1<<(n-3)
    with lzma.open(file,'rb')as f:
        planes=[f.read(stride)for _ in range(n)]
        assert not f.read(1)
    assert all(len(p)==stride and not p[-1]&128 for p in planes)
    def at(y,x):
        pos=y*w+x
        i,bit=divmod(pos,8)
        return sum(((s[i]>>bit)&1)<<k for k,s in enumerate(planes))
    # Use any adjacent pair of exposed sides, reflecting for the convention
    # of Diagram. Only the first 180 cells of each candidate edge are needed.
    for flip_y in (False,True):
        for flip_x in (False,True):
            def v(y,x,fy=flip_y,fx=flip_x):
                return at(h-1-y if fy else y,w-1-x if fx else x)
            a=find_join([v(h-1,x) for x in range(min(180,w))],n)
            if not a:continue
            b=find_join([v(y,0) for y in range(min(180,h))],n)
            if b:return Diagram(n,w,h,v,a,b)
    raise ValueError(f'No pair of joins for {n}-{w}')

def unpack(n,w,file=None):
    """Read the actual file order. Useful for an independent boundary check."""
    file=file or HOME/'seeds'/f'{n}-{w}.bits.xz'
    length=1<<n
    # Decode eight labels in parallel in the lanes of one Python integer.
    spread=[]
    for j in range(256):
        spread.append(sum(((j>>k)&1)<<(32*k) for k in range(8)))
    with lzma.open(file,'rb') as f:
        planes=[f.read(length//8)for _ in range(n)]
        assert not f.read(1) and all(len(p)==length//8 and not p[-1]&128 for p in planes)
    cells=array('I')
    assert cells.itemsize==4
    for row in zip(*planes):
        z=0
        for b in reversed(row):z=2*z+spread[b]
        cells.frombytes(z.to_bytes(32,'little'))
    import sys
    if sys.byteorder!='little':cells.byteswap()
    assert len(cells)==length and cells.pop()==0
    assert len(cells)%w==0
    return cells

def check_cells(cells,n,w):
    """Check the label permutation and trace each boundary, using linear space."""
    length=(1<<n)-1
    assert len(cells)==length and length%w==0
    seen=bytearray(1<<n)
    for x in cells:
        assert x and not seen[x]
        seen[x]=1
    del seen
    stride=w+1
    step=(0,1,stride,-1,-stride)
    for j in range(n):
        b=1<<j
        edge=bytearray(stride*(length//w+1))
        # Orient the exposed unit edges clockwise with black on their right.
        count=0
        for pos,x in enumerate(cells):
            if not (x&b):continue
            y,c=divmod(pos,w)
            p=pos+y
            if y==0 or not cells[pos-w]&b:
                assert not edge[p]
                edge[p]=1
                count+=1
            if c+1==w or not cells[pos+1]&b:
                assert not edge[p+1]
                edge[p+1]=2
                count+=1
            if pos+w>=length or not cells[pos+w]&b:
                assert not edge[p+1+stride]
                edge[p+1+stride]=3
                count+=1
            if c==0 or not cells[pos-1]&b:
                assert not edge[p+stride]
                edge[p+stride]=4
                count+=1
        assert count>0
        first=next(i for i,v in enumerate(edge)if v)
        v=first
        for _ in range(count):
            d=edge[v]
            assert d
            edge[v]=0
            v+=step[d]
        assert v==first
    print(n,w,length//w,'all labels and',n,'single boundary cycles',flush=True)

def special(w):
    if w>1 and not (w+1)&w:return -1,w.bit_length()
    if w>3 and not (w-1)&(w-2):return 1,w.bit_length()-1

def required(n):
    m=(1<<n)-1
    for w in range(3,isqrt(m)+1,2):
        if m%w==0 and not special(w) and not special(m//w):
            yield w

if __name__=='__main__':
    if not __debug__:raise SystemExit('Please run without -O.')
    import sys
    for p in sorted((HOME/'seeds').glob('*.bits.xz')):
        n,w=map(int,p.name.split('.')[0].split('-'))
        if len(sys.argv)>1 and n!=int(sys.argv[1]):continue
        r=read_diagram(n,w,p)
        del r
        check_cells(unpack(n,w,p),n,w)
