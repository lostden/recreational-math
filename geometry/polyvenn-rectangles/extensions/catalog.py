"""Build a diagram for any listed width with an admissible number of sets.

Examples:
    python catalog.py 11 23
    python catalog.py 20 93 10 1
    python catalog.py 120 341 1275 123
The last two calls print one cell without constructing the large grid.
All row and column indices start at zero.
"""
import sys
from math import isqrt
from bridges import repeat
from packed import special,read_diagram,HOME
from quotients import original,quotient

def period(w):
    if w<3 or w%2==0:raise ValueError("width must be odd and at least 3")
    n=1
    a=2
    while a!=1:
        a=2*a%w
        n+=1
    return n

def base(n,w):
    assert w>=3 and ((1<<n)-1)%w==0
    h=((1<<n)-1)//w
    assert h>=3
    if special(w):return original(*special(w),n)
    if special(h):return quotient(*special(h),n)
    small=min(w,h)
    # In these four cases an earlier diagram works in both directions.
    if (n==20 and small in (11,93)) or (n==22 and small in (23,89)):
        a=repeat(base(n//2,small),2)
    else:
        a=read_diagram(n,small)
    assert a.bottom and a.left
    if a.w!=w:a=a.turn()
    return a

def diagram(n,w):
    if n<2 or w<3 or ((1<<n)-1)%w or (1<<n)-1<=w:
        raise ValueError("need a proper divisor of 2**n-1, at least 3")
    if special(w):return original(*special(w),n)
    d=period(w)
    if d>n or n%d:raise ArithmeticError("period")
    a=base(d,w)
    return repeat(a,n//d)

def census(limit,verbose=True):
    seen=set()
    total=0
    for n in range(2,limit+1):
        m=(1<<n)-1
        pairs=[]
        for w in range(3,isqrt(m)+1,2):
            if m%w:continue
            h=m//w
            for k in (w,h):
                r=base(n,k)
                assert (r.w,r.h,r.n)==(k,m//k,n)
                if not special(k):assert r.bottom
                seen.add(k)
            pairs.append(w)
        total+=len(pairs)
        if verbose:print(n,len(pairs),pairs,flush=True)
    widths=set()
    for w in sorted(seen):
        r=period(w)
        assert r<=limit
        d=diagram(2*r,w)
        assert d.w==w and d.h*w+1==1<<(2*r)
        widths.add(w)
    # Include the remaining Mersenne widths, which need at least two periods.
    widths.update((1<<n)-1 for n in range(2,limit+1))
    print('Checked',total,'unordered dimension pairs and',len(widths),'widths.')
    return total,len(widths)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='census':
        if not __debug__:raise SystemExit('Run verification without -O.')
        census(int(sys.argv[2]))
    else:
        n,w=map(int,sys.argv[1:3])
        a=diagram(n,w)
        if len(sys.argv)==5:
            y,x=map(int,sys.argv[3:5])
            if not (0<=y<a.h and 0<=x<w):raise IndexError((y,x))
            print(a.at(y,x))
        else:
            for y in range(a.h):print(*(a.at(y,x)for x in range(w)))
