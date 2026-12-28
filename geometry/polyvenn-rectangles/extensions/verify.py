"""Check every auxiliary block, the seeds and the claims about dimension pairs.
Run without -O. Python 3.10+ stdlib only. A full check reads every cell.
"""
from array import array
from itertools import chain
import sys
from bridges import (COLUMNS, CAP, Diagram, block, grow, repeat, test_join)
from quotients import THREE, basic, original, quotient
from rectangles import rectangle, seed
from check import check, check_tiles, row_test
from packed import HOME, read_diagram, unpack, check_cells, required
from catalog import diagram, census

def blocks():
    for k,cols in COLUMNS.items():
        f=(1<<k)-1
        assert len(cols)==5 and all(sorted(c)==list(range(1<<k)) for c in cols)
        assert [c[0] for c in cols]==[0,0,f,2,0]
        assert cols[1][-1]==f and cols[2][-1]
        row_test(list(zip(*cols)),k)
    for p in range(3,201):
        # The number of old bits can be any a from 1 to p.
        m=(p+4)//5
        assert 3*m<=p<=5*m
    # Exercise repeated columns, coincident centres, opposite orientations
    # and all three stages of the reflected row product.
    g=((5,1,(3,0,2,1)),(3,-1,(5,4,9)),(3,1,(8,6,11,7,10)))
    v,full,last=block(g)
    a=[[v(r,x) for x in range(13)] for r in range(1<<12)]
    assert a[full][0]==4095
    assert all(sorted(c)==list(range(4096)) for c in zip(*a))
    row_test(a,12)
    test_join(13,lambda i:a[-1][i],12,last)
    check_tiles()
    print("All new blocks and a product checked.",flush=True)

def foundations():
    check(CAP,4,False)
    check(THREE,6,False)
    for p in range(2,9):
        s=1<<(p-1)
        a=seed(p)
        assert a==[[basic(p,y,x) for x in range(2*s+1)] for y in range(2*s-1)]
        check(a,2*p,False)
        even=(4**p-1)//3
        assert a[-1][s-1]&(2*even)==2*even and a[-1][s]&even==even
        if p==2:continue
        b=[[basic(p,y,x,True) for x in range(2*s+1)] for y in range(2*s-1)]
        check(b,2*p,False)
        for u in range(s):
            assert b[s][u]==a[2*s-2-u][s+1]
            assert a[s][u]==b[2*s-2-u][s+1]
        for j,g in [(s-2,range(1,2*p-2,2)),
                    (s-1,(*range(0,2*p-2,2),2*p-1)),(s,[2*p-2])]:
            assert all(b[j][0]&(1<<i) for i in g)
    for n in range(4,17):
        for p in range(2,n//2+1):
            for sign in (-1,1):
                if n%(p if sign<0 else 2*p):continue
                a=original(sign,p,n)
                assert a.array()==rectangle("plus" if sign==1 else "minus",p,n)
                if n==2*p:continue
                b=quotient(sign,p,n)
                assert b.bottom and (b.w,b.h)==(a.h,a.w)
                check(b.array(),n,False)
    # Exercise the formulas beyond the range in which we expand an array.
    for p in range(2,23):
        for sign in (-1,1):
            n=(3 if sign<0 else 4)*p
            for t in (n,2*n):
                a=quotient(sign,p,t)
                b=repeat(a,3)
                assert b.bottom and b.w==a.w and b.h*a.w+1==1<<(3*t)
    print("Base diagrams, swaps, earlier formulas and quotient checks passed.",flush=True)

def composed(full):
    a=read_diagram(11,23)
    assert a.bottom and a.left
    check(a.array(),11,False)
    check(a.turn().array(),11,False)
    assert a.turn().turn().array()==a.array()
    for w in (11,93,23,89):
        n=10 if w in (11,93) else 11
        b=read_diagram(n,min(w,((1<<n)-1)//w))
        if b.w!=w:b=b.turn()
        r=grow(b,b)
        assert r.left and r.bottom and r.n==2*n
        if full:
            check_cells(array('I',(r.at(y,x) for y in range(r.h) for x in range(w))),r.n,w)
    a=diagram(12,21)
    check(a.array(),12,False)
    check(diagram(18,21).array(),18,False)
    print("Repetition and side tests passed.",flush=True)

def run(limit,full):
    if not __debug__:raise SystemExit("Do not use optimized mode.")
    blocks()
    foundations()
    composed(full)
    if full:
        for n in range(2,limit+1):
            for w in required(n):
                if n==20 and w in (11,93) or n==22 and w in (23,89):continue
                r=read_diagram(n,w)
                assert r.bottom and r.left
                del r
                check_cells(unpack(n,w),n,w)
    print("Census of proper factor pairs and available widths")
    census(limit)
    print("Full check passed." if full else "Short check passed. Run without --quick for all boundaries.")

if __name__=='__main__':
    run(int(sys.argv[1]),'--quick' not in sys.argv[2:])
