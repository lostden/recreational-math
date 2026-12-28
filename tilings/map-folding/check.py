"""Recalculate 36 map-folding estimates from the cited inputs.
Python 3.10+, standard library. Run without -O. Manas Agarwal with OpenAI Codex.
The calculation of rate, basic and full follows Ada Folio's Lean definitions
in the Leaps in Bounds staircase proofs. See the note for theorem references.
"""
import csv,math
from pathlib import Path
from functools import lru_cache
home=Path(__file__).resolve().parent

@lru_cache(None)
def rate(r,w,q):
    e,c=r*w,r-1
    a=r*(w//2)
    T=e
    faces=[e-max(0,a+1-j) for j in range(e+2)]
    few=[min(k,e-a)for k in range(e+2)]
    disc=max(1,e-a-1)
    for z in range(1,w):
        b=r*((w-z%2)//2)
        K,D=b+q,max(0,e-a-1)
        def shared(F):
            return sum(F[1:min(K,D)+1])+sum(F[1:max(0,D-K)+1])
        def extra(j):
            p=few[max(0,min(D,K)-j,(D+1-j)//2)]
            return j*p+shared([max(0,f-p)for f in few])
        def quota(j):return min(j*disc,extra(j))
        def cap(k):
            return min(k*faces[1],max(faces[k-j]+quota(j) for j in range(min(q,max(0,k-1))+1)))
        t=T+shared(few)
        vals=[min(max(0,t-max(0,b+1-k)),k*T+q*disc,T+q*disc+max(0,k+c-q-1)*faces[1],T+extra(max(0,k+c-1)))for k in range(e+2)]
        f=[];x=0
        for k in range(e+2):
            x=max(x,cap(k));f.append(x)
        disc=T+quota(max(0,q-1))
        faces=vals;few=f;T=t;a=b
    return T
def full(r,w):return max(rate(r,w,q) for q in range(r))
def basic(r,w):return max(rate(r,w,q)for q in range(r-1))
def packed(h,w,hi,lo):
    r=h//2+1
    p=r-1
    # reps (m+1) where h=m+3 odd
    return h*w*(hi//((h-1)*w)*basic(r,w)+lo*math.comb(p+w-1,p)*(full(r,w)-basic(r,w)))

def rounded(h,w,x):
    d=2*h*w
    if min(h,w)>=3 and (h%2 or w%2):d*=2
    return d,x-x%d

def carry(h,w,t):
    if h==3:
        low=rate(2,w,0)
        return 3*w*(t[2]//(2*w)*low+t[1]*(full(2,w)-low))
    return packed(h,w,t[h-1],t[h-2])

def check():
    if not __debug__:raise SystemExit("Use Python without -O.")
    with (home/'bounds.csv').open()as f:
        inputs=list(csv.reader(f))[1:]
        claims={(int(h),int(w)):tuple(map(int,z))for h,w,*z in inputs}
    assert len(claims)==len(inputs)==36
    z=62126788358689957268782327685440
    d,ans=rounded(7,8,z)
    assert claims.pop((7,8))==(z,z,z,d,ans) and ans<z
    with (home/'inputs.csv').open() as f:
        lines=list(csv.reader(f))[1:]
    assert [int(s[0]) for s in lines]==list(range(9,19))
    for line in lines:
        w,new,*bounds=map(int,line)
        if w>16:assert new==w*(prev//(w-1))*((w-1)//2+1)
        prev=new
        old=dict(enumerate(bounds,1))
        a={1:new}
        b={1:new}
        for h in range(2,8):
            if h%2:
                assert old[h]==carry(h,w,old)
                a[h]=carry(h,w,a)
                v=carry(h,w,b)
            else:
                v=a[h]=old[h]
            d,b[h]=rounded(h,w,v)
            assert b[h]<=a[h]<=old[h]
            if h==2 or w<{3:16,4:13,5:11,6:9,7:9}[h] or b[h]==old[h]:continue
            assert claims.pop((h,w))==(old[h],a[h],v,d,b[h])
            print(h,w,b[h])
    assert not claims
    print("All 36 arithmetic checks passed.")

def picture():
    # Model the crease conditions independently for the four pictured stacks.
    from itertools import combinations
    boards=set()
    for r in range(2):
        for s in (1,-1):
            a=[[s*(x-7)%12 for x in row] for row in [[0,1,2,3],[7,6,5,4],[8,9,10,11]]]
            if r:a.reverse()
            flat=tuple(v for row in a for v in row)
            assert sorted(flat)==list(range(12)) and a[1][0]==0
            boards.add(flat)
            for table in (a,list(zip(*a))):
                for side in (0,1):
                    creases=[sorted(t)for i in range(side,len(table)-1,2)
                             for t in zip(table[i],table[i+1])]
                    for (u,v),(x,y) in combinations(creases,2):
                        assert not(u<x<v<y or x<u<y<v)
    assert len(boards)==4
    print("Checked the four 3 by 4 stacks and all their creases.")

if __name__=='__main__':
    check()
    picture()
