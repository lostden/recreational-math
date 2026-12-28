"""An independent geometric test using a quadratic form on open hexagons."""
from fractions import Fraction as F
from math import isqrt,lcm
from functools import lru_cache

hexagon=((1,0),(1,1),(0,1),(-1,0),(-1,-1),(0,-1))
def hits(k,B,C,L):
    """Yield pairs of period indices that admit a monochromatic placement.
    Side squares are 1,B,C, with C opposite the origin. L=1/width^2.
    """
    B,C,L=map(F,(B,C,L))
    assert 0<C<=B<=1 and L>0 and k>=3
    d=(1+B-C)/2
    area=B-d*d
    assert area>0
    scale=lcm(B.denominator,(2*d).denominator)
    a=int(B*scale);b=-int(2*d*scale);c=scale
    def q(u,v):return a*u*u+b*u*v+c*v*v
    target=area*L*scale
    # The two projections lie in [-sqrt(L),sqrt(L)].
    limit=(isqrt(L.numerator//L.denominator)+1)//k
    diff=(isqrt((C*L).numerator//(C*L).denominator)+1)//k
    for i in range(-limit,limit+1):
        for j in range(max(-limit,i-diff),min(limit,i+diff)+1):
            corners=[(i*k+u,j*k+v)for u,v in hexagon]
            z=[q(*p)for p in corners]
            if max(z)<=target:continue
            if min(z)<target or (i,j)==(0,0):
                yield i,j
                continue
            for s,(u,v)in enumerate(corners):
                x,y=corners[s-1]
                e=q(x-u,y-v)
                f=z[s-1]-z[s]-e
                # f*t+e*t^2+z[s], 0<=t<=1. Test an interior minimum.
                if -2*e<f<0 and 4*e*(z[s]-target)<f*f:
                    yield i,j
                    break
def avoids(k,B,C,L):
    return next(hits(k,B,C,L),None) is None
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    import stripe as t
    total=0
    for k,N,l,r in t.ranges:
        for c in (l,(l+r)/2,r):
            for b in (t.b0,F(249,250),F(1)):
                assert avoids(k,b*b,c*c,N*N/(b*b)),(k,b,c,N)
                total+=1
    print('Fixed widths,',total,'exact all-angle checks.',flush=True)
    more=0
    for k in range(3,7):
        for l,r in t.isosceles(k):
            for C in [l,r,(l+r)/2]:
                choices=list(t.choices(k,1,C))
                assert choices
                for m,x,y in choices:
                    for w2 in (x,y,(x+y)/2):
                        assert avoids(k,1,C,1/w2),(k,C,w2)
                        more+=1
        for l,r in t.union(t.isosceles(k)):
            for C in [l,r]:
                if C==1:continue
                x=next(t.choices(k,1,C))[1]
                assert avoids(k,1,C,1/x)
    print('Isosceles cases,',more,'exact checks including endpoints.',flush=True)
    good=bad=0
    for k in range(3,7):
        for v in range(1,25):
            C=F(v,25)
            for B in (max(C,1-C),max(1-C/2,C),F(1)):
                widths=list(t.choices(k,B,C))
                for m,x,y in widths:
                    for w2 in [x,y,(x+y)/2]:
                        assert avoids(k,B,C,1/w2),(k,B,C,w2)
                        good+=1
                if C<F(1,(k-1)**2):
                    for L in range(1,90):
                        ok=any(x*L<=1<=y*L for m,x,y in widths)
                        assert ok==avoids(k,B,C,L),(k,B,C,L,ok)
                        if ok:good+=1
                        else:bad+=1
    print('Further exact comparisons,',good,'avoiding and',bad,'admitting the triangle.')
