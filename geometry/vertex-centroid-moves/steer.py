"""Positive vertex-centroid control. Standard library, exact rational arithmetic.
A point configuration P is a list of d rows of length n. Indices start at 0.
The indices of the d anchors are 0,...,d-1, after an optional relabeling.
"""
from fractions import Fraction as Q
from itertools import combinations
from math import factorial
from functools import reduce
from operator import mul
def eye(n):
    return [[Q(i==j)for j in range(n)]for i in range(n)]
def zero(d,n):
    return [[Q(0)]*n for _ in range(d)]
def transpose(A):
    return list(map(list,zip(*A)))
def flat(A):
    return sum(A,[])
def mat(A,B):
    cols=transpose(B)
    assert len(A[0])==len(B)
    return [[sum(x*y for x,y in zip(row,col))for col in cols]for row in A]
def add(A,B,s=1):
    return [[x+s*y for x,y in zip(a,b)]for a,b in zip(A,B)]
def scale(A,s):
    return [[x*s for x in r]for r in A]
def norm(A):
    return sum(map(abs,flat(A)))
def vector_norm(v):
    return sum(map(abs,v))
def opnorm(A):
    return max(map(vector_norm,transpose(A)))
def eliminate(A,want_inverse=False):
    n=len(A)
    U=eye(n)
    T=[list(map(Q,r))+(z if want_inverse else [])for r,z in zip(A,U)]
    det=Q(1)
    for j in range(n):
        k=next((i for i in range(j,n)if T[i][j]),-1)
        if k<0:
            if want_inverse:raise ArithmeticError('singular')
            return Q(0)
        if j!=k:T[j],T[k]=T[k],T[j];det=-det
        x=T[j][j]
        det*=x
        T[j]=[y/x for y in T[j]]
        for i in (range(n)if want_inverse else range(j+1,n)):
            if i==j or not T[i][j]:continue
            z=T[i][j]
            T[i]=[x-z*y for x,y in zip(T[i],T[j])]
    if want_inverse:return [r[n:]for r in T]
    return det
def inverse(A):
    return eliminate(A,True)
def basis(A):
    # Return indices of independent columns, in order.
    seen={}
    indices=[]
    for i,v in enumerate(transpose(A)):
        v=list(map(Q,v))
        for j,z in seen.items():
            if v[j]:v=[x-v[j]*y for x,y in zip(v,z)]
        pivot=next((j for j,x in enumerate(v)if x),None)
        if pivot is None:continue
        seen[pivot]=[x/v[pivot]for x in v]
        indices.append(i)
    return indices
def centers(P):
    return [[Q(len(r)*x-sum(r),len(r)-1)for x in r]for r in P]
def anchors(P):
    d=len(P)
    return [r[:d]for r in centers(P)]
def control(P,i,t):
    """Do a move of multiplier 1+t, without using an n by n matrix."""
    assert t>-1
    n=len(P[0])
    A=[list(r)for r in P]
    for r in A:
        r[i]+=Q(t)*(r[i]-Q(sum(r)-r[i],n-1))
    return A
def path(P,instructions):
    yield P
    for i,t in instructions:
        P=control(P,i,t)
        yield P
def generators(n):
    W=centers(eye(n))
    return [[[row[i]if i==j else Q(0)for j in range(n)]for row in W]for i in range(n)]
def columns(n,d,t):
    """Return conjugates ordered by stage. Moving the next anchor comes last."""
    X=generators(n)
    T=eye(n);U=eye(n)
    C={}
    for s in range(d+1):
        order=[i for i in range(n) if i!=s]+[s]
        for i in order:
            if i==s-1:continue
            C[i,s]=mat(mat(T,X[i]),U)
        if s<d:
            u=(s+1)*t
            T=mat(T,add(eye(n),X[s],u))
            U=mat(add(eye(n),X[s],-u/(1+u)),U)
    for i in range(d):
        C[i,i+1]=C[i,i]
    return C
def expanded(P,t):
    d=len(P);n=len(P[0]);alpha=Q(-1,n-1)
    C=columns(n,d,t)
    def D(i,j):
        return scale(add(C[i,j+1],C[i,j],-1),1/(alpha*(j+1)*t))
    blocks=[C[i,0]for i in range(d)]
    blocks+=[D(i,j)for i,j in combinations(range(d),2)]
    blocks+=[scale(add(D(i,j),D(j,i)),1/t)for i,j in combinations(range(d),2)]
    blocks+=[D(i,j)for i in range(d,n)for j in range(d)]
    return transpose([flat(mat(P,R))for R in blocks])
def limit(P):
    """Build the limiting matrix without using t or conjugation."""
    d=len(P);n=len(P[0]);alpha=Q(-1,n-1)
    W=centers(P)
    def F(i,j):
        return [[row[i]if k==j else Q(0) for k in range(n)]for row in W]
    def H(i,j):
        return add(F(j,i),F(i,j),-1)
    blocks=[F(i,i)for i in range(d)]
    blocks+=[H(i,j)for i,j in combinations(range(d),2)]
    for i,j in combinations(range(d),2):
        # s=1,...,d in the note. Store i,j,s one lower in Python.
        B=add(scale(add(F(i,j),F(j,j),-alpha),j+1),add(F(j,i),F(i,i),-alpha),i+1)
        for s in range(i,j):
            if s==i:
                comm=add(add(scale(F(i,i),2*alpha),F(i,j),-1),F(j,i),-1)
            else:
                comm=scale(add(add(F(s,i),F(i,s)),add(F(s,j),F(j,s)),-1),alpha)
            B=add(B,comm,s+1)
        blocks.append(B)
    blocks+=[H(i,j)for i in range(d,n)for j in range(d)]
    return transpose(list(map(flat,blocks)))
def choose(P,t):
    """Maximize by exchanges while retaining the d forward moves."""
    n=len(P[0]);d=len(P)
    C=columns(n,d,t)
    idx=[(i,s)for i,s in C if s!=i+1]
    A=transpose([flat(mat(P,C[u]))for u in idx])
    fixed=[idx.index((j,j))for j in range(d)]
    perm=fixed+[v for v in range(len(idx))if v not in fixed]
    yes=[perm[v]for v in basis([[row[i]for i in perm]for row in A])]
    if not set(fixed)<=set(yes):raise ArithmeticError('reduce t')
    if len(yes)!=n*d:raise ArithmeticError('reduce the excursion size or relabel the anchors')
    while True:
        yes=sorted(yes)
        J=[[row[i]for i in yes]for row in A]
        R=inverse(J)
        test=mat(R,A)
        ratio,a,b=max((abs(q),i,j)for i,row in enumerate(test)if yes[i]not in fixed for j,q in enumerate(row))
        if ratio<=1:break
        assert b not in yes
        yes[a]=b
    return [idx[i]for i in yes],J,R
def moves(d,t,index,x):
    """Merge the helper multipliers with the preceding moves of the same vertex."""
    assert len(index)==len(x)
    plan=[]
    positions=dict(zip(index,x))
    for s in range(d+1):
        for i,r in index:
            if r==s and (s==d or i!=s):plan.append((i,positions[i,r]))
        if s<d:
            u=(s+1)*t
            plan.append((s,(1+u)*(1+positions.get((s,s),0))-1))
    for s in reversed(range(d)):
        u=(s+1)*t
        plan.append((s,-u/(1+u)))
    assert len(plan)==len(x)+d
    return plan
def endpoint(P,t,index,x):
    return list(path(P,moves(len(P),t,index,x)))[-1]
def rank_test(P):
    """The missing dimension at order two is the nullity of the quadratic-form test."""
    d=len(P);n=len(P[0])
    X=generators(n)
    blocks=[mat(P,u)for u in X]
    blocks+=[mat(P,add(mat(X[i],X[j]),mat(X[j],X[i]),-1)) for i,j in combinations(range(n),2)]
    dim2=len(basis(transpose(list(map(flat,blocks)))))
    E=[[v[i]*v[j]for i in range(d)for j in range(i,d)]for v in transpose(centers(P))]
    deficiency=d*(d+1)//2-len(basis(E))
    assert dim2+deficiency==d*n
    return deficiency
def test(P,t,full=True):
    d=len(P);n=len(P[0]);N=n*d
    H=eliminate(anchors(P))
    assert H
    B=limit(P)
    expected=abs(H)**n*reduce(mul,(j-i for i,j in combinations(range(d),2)),1)
    assert abs(eliminate(B))==expected
    V=expanded(P,t)
    assert eliminate(V)
    miss=rank_test(P)
    if not full:return miss
    ids,J,R=choose(P,t)
    assert mat(R,J)==eye(N)
    z=[Q(0)]*N
    plan=moves(d,t,ids,z)
    assert len(plan)<=N+d and endpoint(P,t,ids,z)==P
    # The actual endpoint is affine in each single coefficient separately.
    # The following rational secants are the exact columns of the Jacobian.
    for i,col in enumerate(transpose(J)):
        x=z.copy();x[i]=Q(1,19)
        got=flat(add(endpoint(P,t,ids,x),P,-1))
        assert [19*v for v in got]==col
    return miss
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    from random import Random
    rnd=Random(58060)
    special=[
        [[-1,1,1,-1],[-1,-1,1,1]],
        [[-1,1,2,-1],[-1,-1,1,1]],
        [[1,0,-1,0,0],[0,1,0,-1,0]],
        [[1,0,0,-1,0,0],[0,1,0,0,-1,0],[0,0,1,0,0,-1]],
        [[1,0,0,-1,0,0,0,0],[0,1,0,0,-1,0,0,0],[0,0,1,0,0,-1,0,0]]]
    for P in special:
        print('Special configuration',len(P),len(P[0]),'order-two deficiency',test(P,Q(1,16)))
    tests=0
    for d in range(2,6):
        for n in range(d+1,d+5):
            while True:
                P=[[rnd.randint(-8,8)for j in range(n)]for i in range(d)]
                if eliminate(anchors(P)):break
            test(P,Q(1,23))
            tests+=1
        print('All tests through dimension',d,'passed.',flush=True)
    print(tests+len(special),'examples, exact rational arithmetic.')
