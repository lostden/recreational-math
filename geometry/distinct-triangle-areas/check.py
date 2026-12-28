"""Check the arc count by exact integers on finite test cases. No packages needed."""
from collections import Counter
from itertools import combinations

def det(u,v):
    return u[0]*v[1]-u[1]*v[0]
def sub(u,v):
    return u[0]-v[0],u[1]-v[1]
def area2(a,b,c):
    return det(sub(b,a),sub(c,a))
def hull(points):
    def chain(ps):
        t=[]
        for x in ps:
            while len(t)>=2 and area2(t[-2],t[-1],x)<=0:
                t.pop()
            t.append(x)
        return t[:-1]
    s=sorted(set(points))
    return chain(s)+chain(reversed(s))

def check(p):
    n=len(p)
    assert n>=3 and len(hull(p))==n
    # The check below uses both the fan construction and a count by arcs.
    a=[[area2(p[i],p[(i+1)%n],x) for x in p] for i in range(n)]
    counts=[]
    for t in range(n):
        f=Counter(a[i][t] for i in range(n) if t not in (i,(i+1)%n))
        assert min(f)>0 and sum(f.values())==n-2
        counts.append((sum(m*(m-1)//2 for m in f.values()),len(f)))
    hits=0
    for i in range(n):
        for d in range(1,n):
            j=(i+d)%n
            cnt=sum(a[i][(i+k)%n]==a[j][(i+k)%n] for k in range(2,d))
            assert cnt<=int(d>=3)
            hits+=cnt
    assert hits==sum(t[0] for t in counts)<=n*(n-3)
    if n>=7:
        assert hits<n*(n-3)
    assert min(counts)[1]>=(n+2)//3 if n!=4 else min(counts)[1]>=1
    return hits,max(d for _,d in counts)

def main():
    total=Counter()
    for k in (3,4,5,6,7,8):
        for p in combinations([(i,j) for i in range(4) for j in range(4)],k):
            h=hull(p)
            if len(h)==k:
                check(h)
                total[k]+=1
    print('Strict polygons in the 4 by 4 grid, by size:',dict(total))
    for k in range(3,52):
        p=[(i,i*i) for i in range(k)]
        check(p)
        check(hull(p+[(-x,-y-1) for x,y in p]))
    for r in (5,25,65,85,325,1105):
        p=hull({(i,j) for i in range(-r,r+1)
                    for j in [int((r*r-i*i)**0.5)] if i*i+j*j==r*r}
              |{(i,-j) for i in range(-r,r+1)
                    for j in [int((r*r-i*i)**0.5)] if i*i+j*j==r*r})
        hits,d=check(p)
        print(len(p),'vertices,',hits,'ties across all fans, best fan has',d,'areas')
    print('All checks passed.')
if __name__=='__main__':
    main()
