"""Manas Agarwal | Math Magic, June 2003. Construction and checks with OpenAI Codex.
Python 3.10 or later. The grid can be very large for large inputs.
"""
from math import gcd
from functools import reduce

def value(row, b):
    t = 0
    for digit in row:
        t = t*b + digit
    return t

def construct(b,d):
    assert b >= 3 and d > 0 and d % b
    u,r = d,0
    while gcd(b,u)>1:
        u //= gcd(b,u)
        r += 1
    v=d//u
    h=1
    while (b**h-1)%u: h+=1
    ell=1
    while b**ell<=d: ell+=1
    t=max(3*ell,r+u*h)
    x=0
    for j in range(r):
        mod = gcd(b**(j+1),v)
        x+=next(i*b**j for i in range(1,b) if (x+i*b**j)%mod==0)
    x+=sum(b**j for j in range(r,t))
    for j in range(u-1):
        if x%u==0: break
        x+=b**(r+j*h)
    assert x%d==0 and x>d
    q=2*h
    while q<t+4 or q<8:q+=2*h
    L=u*q
    def digits(y):
        return [y//b**j%b for j in reversed(range(t))]
    U=[x,x-d,0]+[d*b**j for j in range(t-ell+1)]
    U+=[0]*(q-len(U))
    V=U[:]; V[2]=x
    T=[digits(y) for y in U]*(2*u)
    S=[digits(y) for y in V]*(2*u)
    k=L//2
    edges=[(0,1)]+[(2+i,2+(i+1)%k) for i in range(k)]+[(2,4)]
    edges+=list(zip([2+i for i in range(k) if i not in (0,2)],range(2+k,L)))
    A=[[1+int(i in edge) for edge in edges] for i in range(L)]
    C=[[3-z for z in row] for row in A]
    grid=[a+c for a,c in zip(A,C)]+[c+a for a,c in zip(A,C)]
    grid=[p+s for p,s in zip(grid,T)]+[list(row)+[0]*t for row in zip(*S)]
    return grid

def confirm(b,d):
    g=construct(b,d)
    n=len(g)
    lines=g+list(zip(*g))
    assert all(len(t)==n and t[0]!=0 and all(0<=w<b for w in t) for t in lines)
    nums=[value(t,b) for t in lines]
    assert len(set(nums))==2*n and reduce(gcd,nums)==d
    return n

if __name__=='__main__':
    examples=[(b,d) for b in range(3,17) for d in range(1,7) if d%b]+[(10,25),(10,16),(12,18),(12,32),(12,54),(12,81),(30,100)]
    for b,d in examples: confirm(b,d)
    print('Distinct-line gcd construction tested on',len(examples),'input pairs.')
