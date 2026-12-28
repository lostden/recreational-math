from math import isqrt
from fractions import Fraction
def admissible(n,L,K):
    if 2*n-1+L-1 >=(K+1)**2 or L>8*n:return False
    for b in range(1,(L-1)//8+1):
        g=n-b;P=(b-1)*g+(K+b)**2
        if (L-1)*P >= 8*max(b,4)*g*(n-1):return False
        if b<4 and 3*P>=g*(n-1):return False
    return True
def choice(n):
    assert n%4==1 and isqrt(2*n-1)**2!=2*n-1
    L=1
    while L<=8*n and admissible(n,L,isqrt(2*n-2+L)):L+=1
    L-=1
    K=isqrt(2*n-2+L)
    # The excess is an integral multiple of sixteen
    H=(L+15)//16*16
    q=10**8
    p=isqrt(q*q*(n*(n-1)+H)//(n*(n-1)))
    assert n*(n-1)*(p*p-q*q)<=H*q*q and q<=p<n*q
    B=(n*q+(n-1)*p)*(n*q-p)**(n-1)
    den=q**n
    D=(isqrt(B//den)>>(n-1))<<(n-1)
    assert (D+2**(n-1))**2*den>B
    return n,L,K,H,p,q,D
orders=[n for n in range(65,120,4)if isqrt(2*n-1)**2!=2*n-1]
if __name__=='__main__':
    for n in orders:
        _,L,K,H,p,q,D=choice(n)
        print(n,L,K,H,p,round((1-D/isqrt((2*n-1)*(n-1)**(n-1)))*100,5))
