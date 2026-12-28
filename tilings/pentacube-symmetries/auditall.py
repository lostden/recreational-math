"""Independent checks of the group list, the 899 entries and the 469 witnesses.
These checks establish the upper bounds. Replaying the searches is required
for the negative results, including minimality when the value exceeds 1.
"""
from validate import *
from rebuild import read,rotate

def allgroups():
    e=matrix(sigs['e'])
    # Generate every subgroup by adjoining one element at a time.
    # The subgroup produced is its queue entry, with generators kept only
    # to speed up the next closure computation.
    initial=frozenset([e])
    seen={initial:()}
    todo=[initial]
    for H in todo:
        for x in allops:
            if x in H:continue
            gen=seen[H]+(x,)
            S=set(H)
            cells=list(H)
            for a in cells:
                for b in gen:
                    z=mul(a,b)
                    if z not in S:
                        S.add(z);cells.append(z)
            K=frozenset(S)
            if K not in seen:
                seen[K]=gen
                todo.append(K)
    return {u for u in seen if len(u)%2==0}

@lru_cache(None)
def conjugates(g):
    def inverse(v):
        s=matrix(sigs['e'])
        return next(h for h in allops if mul(h,v)==s)
    return {frozenset(mul(mul(y,k),inverse(y)) for k in group(g))for y in rotations}

def classes():
    A=allgroups()
    count=len(A)
    for name in groups:
        G=conjugates(name)
        assert G<=A
        A-=G
    assert not A and len(groups)==31
    print(count,'even subgroups, covered without overlap by 31 conjugacy classes.')

def table():
    with open('minima.csv',newline='') as f:
        rd=csv.reader(f)
        keys=next(rd)[2:]
        assert keys==[k for k,p,H in catalogue()]
        mini={}
        for g,size,*t in rd:
            assert len(t)==len(keys) and int(size)==len(group(g))
            for k,v in zip(keys,t):
                assert (g,k)not in mini and v in ('1','3','5','7','9','>9')
                mini[g,k]=int(v)if v!='>9'else None
    assert len(mini)==899
    return mini

def verify(spec,typ,k,t):
    pts=sum(t,())
    assert len(set(pts))==len(pts) and face(pts)
    assert all(ns(piece) in spec[k]for piece in t)
    target=ns(pts)
    sym={m for m in allops if ns(act(pts,m))==target}
    assert any(H<=sym for H in conjugates(typ)),(typ,k)
    return len(sym)
def proofs(mini):
    spec={k:{ns(tuple(s)) for s in rotate(q,both)} for k,q,both in read()}
    assert spec=={k:images(p,G) for k,p,G in catalogue()}
    seen={}
    for (typ,k),t in cube('solutions.txt'):
        assert (typ,k)not in seen and len(t)==mini[typ,k]
        seen[typ,k]=verify(spec,typ,k,t)
    assert set(seen)=={k for k in mini if mini[k]}
    assert len(seen)==469
    print('Checked',len(seen),'construction records by independent rotations, connectivity and group action.')
    with open('effort.csv',newline='')as f:
        h=defaultdict(dict)
        for r in csv.DictReader(f):
            k=r['group'],r['piece']
            n=int(r['n'])
            assert n not in h[k] and int(r['recursive_calls'])>=0
            h[k][n]=r['outcome']
    assert set(h)=={k for k in mini if len(group(k[0]))>2}
    for k,D in h.items():
        assert D=={j:('hit' if j==mini[k] else 'no')for j in range(1,(mini[k]or 9)+1,2)}
    with open('census.csv',newline='') as f:
        data=[(g,k,*map(int,a))for g,k,*a in list(csv.reader(f))[1:]]
    assert len(data)==116 and len({(g,k)for g,k,*_ in data})==116
    assert all(n==mini[g,k] for g,k,n,*_ in data)
    assert sum(r[3]for r in data)==13341
    print('Summary and search records agree.',dict(Counter(mini.values())))
    if '--lists' in sys.argv:
        assert list(checked(['twofold.txt']))==data
        print('Verified all 13,341 minimum tilings against the 116 rows of census.csv.')
    for arg in sys.argv[1:]:
        if arg.startswith('--'):continue
        b=set()
        for (g,k),t in cube(arg):
            assert mini[g,k]==len(t)
            verify(spec,g,k,t)
            b.add((g,k))
        assert b=={k for k in mini if mini[k] and len(group(k[0]))>2}
        print(arg,'matches all 324 upper bounds for the 26 larger groups.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    classes()
    proofs(table())
