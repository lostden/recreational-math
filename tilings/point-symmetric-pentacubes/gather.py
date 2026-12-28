"""Certify, group and compare all smallest inversion-symmetric pentacube solids."""
from shapes import *
import csv,sys
from collections import defaultdict,Counter
def decode(i,b):
    x=(i+b//2)%b-b//2
    j=(i-x)//b
    y=(j+b//2)%b-b//2
    return x,y,(j-y)//b
def transform(t,g):return tuple(sorted(op(q,g)for q in t))
def orient(a,G):
    return min(tuple(sorted(transform(t,g)for t in a))for g in G)
def flatten(a):return tuple(sorted(q for t in a for q in t))
def canonshape(a,G):
    s=flatten(a)
    return min(transform(s,g)for g in G)
def sym(a,G):
    b=flatten(a)
    return tuple(g for g in G if transform(b,g)==b)
def readone(f,b=81):
    forms=defaultdict(set)
    sets=defaultdict(set)
    ref={k:(images(p,G),G)for k,p,G in catalogue()}
    for line in Path(f).read_text().splitlines():
        k,L,*data=line.split()
        P,G=ref[k]
        L=int(L)
        assert len(data)==5*L and L%2
        a=tuple(tuple(decode(int(t),b)for t in data[i:i+5])for i in range(0,5*L,5))
        assert all(norm(t)in P for t in a)
        z=set(flatten(a))
        assert len(z)==L*5 and all((-i,-j,-h)in z for i,j,h in z)
        c={(0,0,0)}
        while True:
            s=c|{q for q in z if any(sum(abs(i-j)for i,j in zip(q,t))==1 for t in c)}
            if s==c:break
            c=s
        assert c==z
        y=orient(a,G)
        forms[k].add(y)
        sets[k].add(canonshape(y,G))
    return forms,sets
def readall(files,b):
    T,U={},{}
    for f in files:
        A,B=readone(f,b)
        for k in A:
            if k in T:assert T[k]==A[k]
            T[k],U[k]=A[k],B[k]
    return T,U
def table(T,U,save=None):
    rows=[]
    for k,p,G in catalogue():
        if k not in T:continue
        L,={len(a)for a in T[k]}
        # Count shapes using all 48 operations, including for one-handed input.
        S={canonshape(a,allops)for a in T[k]}
        plain={s for s in S if sum(transform(s,g)==s for g in allops)==2}
        assert len(S)==len(U[k]) # inversion already preserves each solid
        counts=Counter(canonshape(a,allops)for a in T[k])
        row=(k,L,len(T[k]),len(S),len(plain),max(counts.values()))
        rows.append(row)
        print(*row,flush=True)
    if save:
        with (save/'counts.csv').open('w',newline='')as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['piece','minimum','tilings','solids','only_inversion','most_tilings_of_one_solid'])
            w.writerows(rows)
        with (save/'examples.txt').open('w',newline='')as f:
            for k in T:
                for a in sorted(T[k]):
                    print(k,len(a),*(pack(x)for t in a for x in t),file=f)
    return rows
if __name__=='__main__':
    T,U=readall(sys.argv[1:],81)
    table(T,U)
