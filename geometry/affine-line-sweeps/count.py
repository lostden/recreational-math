"""Evaluate the three sweep bounds exactly, and check the four-line example."""
from fractions import Fraction
from math import factorial, prod,comb
from itertools import combinations
def bound(n):
    assert n>=2
    m=comb(n,2)
    d=prod(factorial(i) for i in range(1,n))
    w,r=divmod(factorial(m),d)
    assert not r
    # Second evaluation by choosing the slots of each label in turn.
    z=1
    left=m
    for i in range(n-1,0,-1):
        z*=comb(left,i)
        left-=i
    assert not left and z==w
    return w<<m
def example():
    lines=[(3,0),(2,1),(1,2),(1,4)]
    slots=[]
    for (i,(a,b)),(j,(c,d)) in combinations(enumerate(lines,1),2):
        x=Fraction(d-b,a-c) if a!=c else 0
        assert x>0 or a==c
        slots.append((x,i,j))
    slots.sort()
    code=[s[1]for s in slots]
    bits=[int(slots[0][0]==0)]+[int(u[0]!=v[0])for u,v in zip(slots,slots[1:])]
    assert code==[3,1,1,2,1,2] and bits==[1,1,0,0,1,1]
    print('Labels',code,'bits',bits)
    assert [x for x,i,j in slots]==[0,1,1,1,2,3]
    assert bound(4)==3840
if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled')
    example()
    old=[46**45,3**220,3**286]
    for n,a in enumerate(old,10):
        b=bound(n)
        assert b<a
        print(n,comb(n,2),b)
