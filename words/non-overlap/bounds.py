"""Finite upper bounds on binary non-overlapping codes, using integer arithmetic."""
from fractions import Fraction as F
from math import isqrt

def contact(n):
    # The maximum of 2(2x-1)/((2+x)x^n) occurs at the positive root of
    # 2nx² + (3n-5)x - 2n = 0. Pick a rational tangent near this root.
    scale=10**7
    s=3*n-5
    t=isqrt((s*s+16*n*n)*scale**2)-s*scale
    return F(t//(4*n),scale)

def estimate(n):
    assert n>=30
    t=contact(n)
    r=F(n,n-1)*(2+2*t-2*t*t)/5
    assert 0<r and (2+t)>0
    assert (n-1)*5*r==n*(2+2*t-2*t*t)
    return 10*r / (n*(2+t)**2 * r**n)

if __name__=='__main__':
    old=[11190039,21644022,41909716,81232962,157602775,306044776]
    for n,x in enumerate(old,30):
        t=contact(n);z=estimate(n)
        print(n,t,int(z),x-int(z),round(100-100*float(z)/x,3),float(z)-int(z))
        assert int(z)<x
