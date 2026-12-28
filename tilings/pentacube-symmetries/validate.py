"""Verify the unmarked tilings, symmetries and twofold counts."""
from types3 import *
from collections import Counter,defaultdict
import csv
def ns(a):
    u=tuple(min(z)for z in zip(*a))
    return tuple(sorted((x-u[0],y-u[1],z-u[2]) for x,y,z in a))
def act(t,g):
    (r,i),(s,j),(w,k)=g
    return tuple((x[i]*r,x[j]*s,x[k]*w)for x in t)
def cube(path):
    with open(path)as f:
        for row in f:
            typ,k,n,*d=row.split()
            v=int(n)
            assert 0<v<=9 and v%2==1 and 5*v==len(d)
            a=[undo(int(x))for x in d]
            yield (typ,k),tuple(tuple(a[j:j+5])for j in range(0,len(a),5))
def face(U):
    a=set(U);q=[a.pop()]
    for x,y,z in q:
        for u in [(x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)]:
            if u in a:q.append(u);a.remove(u)
    return not a
@lru_cache(None)
def types(k):
    g=group(k)[1]
    return {m for m in allops if any(mul(g,j)==mul(j,m)for j in allops)}
def checked(files):
    specs={k:(images(p,G),G) for k,p,G in catalogue()}
    solids=defaultdict(Counter)
    strict=defaultdict(set)
    seen=defaultdict(set)
    order={}
    for path in files:
        for key,t in cube(path):
            g,k=key
            U,G=specs[k]
            order.setdefault(key,len(t))
            assert order[key]==len(t)
            pts=sum(t,())
            assert len(set(pts))==len(pts) and face(pts)
            assert all(ns(piece) in U for piece in t)
            assert all(max(v)-min(v)<len(pts)for v in zip(*pts))
            A=ns(pts)
            signs=set()
            least=None
            codebook=set()
            for m in allops:
                b=ns(act(pts,m))
                if b==A:signs.add(m)
                if least is None or b<least:least=b
                if m in G:
                    # Use the position of the least cell in each tile to
                    # identify the partition after normalizing translations.
                    w=act(pts,m)
                    u=[code(z)for z in w]
                    start=min(u)
                    codebook.add(tuple(sorted(tuple(sorted(x-start for x in u[j:j+5]))for j in range(0,len(u),5))))
            assert signs & types(g),(key,A)
            canonical=min(codebook)
            assert canonical not in seen[key],key
            seen[key].add(canonical)
            solids[key][least]+=1
            if len(signs)==2:strict[key].add(least)
    for typ,k in sorted(order):
        s=solids[typ,k]
        e=strict[typ,k]
        yield typ,k,order[typ,k],sum(s.values()),len(s),sum(s[q]for q in e),len(e),max(s.values())
def compare(path,table,save=False):
    rows=[]
    ref={(g,k):tuple(map(int,b))for g,k,*b in (line.split()for line in Path(table).read_text().splitlines()) if g!='K6'}
    for row in checked([path]):
        g,k,*v=row
        if g=='K6':continue
        assert ref[g,k]==tuple(v),(row,ref[g,k])
        print(*row,flush=True)
        rows.append(row)
    assert len(rows)==116
    if save:
        with open('census.csv','w',newline='')as out:
            w=csv.writer(out,lineterminator='\n')
            w.writerow('symmetry piece minimum tilings solids exact_tilings exact_solids maximum_tilings'.split())
            w.writerows(rows)
    print('Verified all',sum(z[3]for z in rows),'records in',len(rows),'cases.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    compare(*sys.argv[1:3],save='--write'in sys.argv[1:])
