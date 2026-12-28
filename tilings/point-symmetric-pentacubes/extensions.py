"""Postprocess the eleven cases where the smallest solids have extra symmetry."""
from compare import *
from extras import plus_two
@lru_cache(None)
def basis(group):
    def matrix(g):
        return tuple(pack(op(t,g))for t in [(1,0,0),(0,1,0),(0,0,1)])
    return tuple(map(matrix,group))
@lru_cache(maxsize=50000)
def step(point,m):
    i,j,k=point
    return i*m[0]+j*m[1]+k*m[2]
def image(t,m):
    return tuple(sorted(step(q,m)for q in t))
@lru_cache(None)
def rooted(t,group):
    a=[(image(t,g),g) for g in basis(group)]
    least=min(a)[0]
    return tuple(g for v,g in a if v==least)
def unique(t,group):
    centre,=(p for p in t if (0,0,0)in p)
    return min(tuple(sorted(image(r,g)for r in t))for g in rooted(tuple(sorted(centre)),group))
def layers(T):
    for i in T:
        yield tuple(tuple(unpack(x)for x in z)for z in i)
def canonical_solid(t):
    cells=flatten(t)
    best=None
    count=0
    for m in basis(tuple(allops)):
        v=image(cells,m)
        if best is None or v<best:
            best=v
            count=1
        elif v==best:count+=1
    return best,count
def read_size(tag,n,ref):
    groups=defaultdict(set)
    b=81 if tag=='odd' else 101
    with open(tag+'-'+str(n)+'.txt')as f:
        for s in f:
            k,i,*v=s.split()
            assert int(i)==n and len(v)==5*n
            V,G=ref[k]
            w=[decode(int(x),b)for x in v]
            assert len(set(w))==len(w) and {(-x,-y,-z)for x,y,z in w}==set(w)
            t=tuple(tuple(sorted(w[i:i+5]))for i in range(0,len(w),5))
            assert all(norm(u)in V for u in t)
            groups[k].add(unique(t,G))
    return groups
def compare(A,C,save=False,limit=9):
    rows=[]
    ref={k:(images(p,G),tuple(G))for k,p,G in catalogue()}
    for n in range(3,limit+1,2):
        E=read_size('odd',n,ref)
        F=read_size('second',n,ref)
        for k,p,G in catalogue():
            if k not in C or len(next(iter(C[k])))!=n:continue
            for a in A[k]:
                for t in plus_two(a,p,G):E[k].add(unique(t,tuple(G)))
            assert E[k]==F[k],(k,len(E[k]),len(F[k]))
            assert all(unique(x,tuple(G))in E[k]for x in C[k])
            solids=Counter()
            for t in layers(E[k]):
                assert flood(set(flatten(t)),(0,0,0))==set(flatten(t))
                shape,count=canonical_solid(t)
                if count==2:solids[shape]+=1
            row=(k,n,sum(solids.values()),len(solids),max(solids.values()))
            rows.append(row)
            print(*row,flush=True)
        assert set(E)==set(F)=={k for k in C if len(next(iter(C[k])))==n}
    if limit<9:return
    assert len(rows)==11
    if save:
        with open('extra-counts.csv','w',newline='')as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['piece','minimum_inversion_only','tilings','solids','most_tilings_of_one_solid'])
            w.writerows(rows)
    with open('extra-counts.csv',newline='')as f:
        reader=csv.reader(f)
        next(reader)
        assert [list(map(str,row))for row in rows]==list(reader)
    print('Both extension searches give identical lists.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    A,B=readall(['examples.txt'],81)
    C,D=readall(['only.txt'],81)
    compare(A,C,'--write'in sys.argv,7 if '--short'in sys.argv else 9)
