"""Certify an exact ten-move deformation of a square by rational bounds.
Run in the same directory as steer.py. No external packages are required.
"""
from steer import *
from itertools import product
P=[[-1,1,1,-1],[-1,-1,1,1]]
target=[[-1,1,Q(1,2),-1],[-1,-1,1,1]]
t=Q(1)
index=[(3,0),(0,0),(2,1),(3,1),(1,1),(0,2),(3,2),(2,2)]
x0=[Q(x,10**7)for x in [2567869,-585260,-2729259,975557,-395768,268915,-1823517,2337017]]
radius=Q(1,100000)
def turn(A,i):
    x,y=A
    return (x[i-1]-x[i-2])*(y[i]-y[i-2])-(y[i-1]-y[i-2])*(x[i]-x[i-2])
def times(x):
    return moves(2,t,index,x)
def coeff():
    # A move is a constant part plus one variable times a constant part.
    # Expand every entry of the final position at x0 by the product rule.
    terms={0:P}
    for j,(i,v)in enumerate(times(x0)):
        new={}
        for mask,A in terms.items():
            new[mask]=control(A,i,v)
            if j<8:
                h={1:2,4:3}.get(j,1)
                new[mask+(1<<j)]=add(control(A,i,v+h),new[mask],-1)
        terms=new
    return {k:flat(a)for k,a in terms.items()}
def mv(A,v):
    return [sum(x*y for x,y in zip(r,v))for r in A]
def certify():
    ids,J,R=choose(P,t)
    assert ids==index
    assert list(path(P,times([0]*8)))[-1]==P
    assert [i for i,v in times(x0)]==[3,0,2,3,1,0,3,2,1,0]
    coef=coeff()
    assert len(coef)==256
    derivative=transpose([coef[1<<i]for i in range(8)])
    R=inverse(derivative)
    y=[v-u for u,v in zip(coef[0],flat(target))]
    shift=max(map(abs,mv(R,y)))
    # Radius and derivative use the max norm in this worked example.
    high=[Q(0)]*8
    for k,b in coef.items():
        e=k.bit_count()
        if e<2:continue
        w=mv(R,b)
        for i,s in enumerate(w):
            high[i]+=e*abs(s)*radius**(e-1)
    assert shift<Q(1,10**7) and max(high)<Q(1,100)
    # The signed turn of each triple at any prefix is multi-affine in
    # all controls. Varying one changes the matrix by a rank-one term.
    corners=0
    low=Q(1000)
    for delta in product([radius,-radius],repeat=8):
        x=[a+v for a,v in zip(x0,delta)]
        plan=times(x)
        assert all(1+v>0 for i,v in plan)
        places=list(path(P,plan))
        for A in places:
            low=min(low,*(turn(A,i)for i in range(4)))
            corners+=4
        # Compare the direct execution to the expanded polynomial.
        if corners==44:
            weights={0:Q(1)}
            for i,z in enumerate(delta):
                weights.update({k+(1<<i):z*v for k,v in weights.items()})
            assert flat(places[-1])==[sum(coef[k][j]*v for k,v in weights.items())for j in range(8)]
    assert low>Q(11,5) and corners==11264
    print('At the center, the correction is less than 1/10000000.')
    print('Contraction below 1/100.')
    print(corners,'signed determinants above 11/5.')
    print('The target is reached exactly. All ten moves preserve strict convexity.')
    for j,(i,v)in enumerate(times(x0),1):print(j,'ABCD'[i],1+v)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    certify()
