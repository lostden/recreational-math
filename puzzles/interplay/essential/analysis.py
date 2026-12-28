from pairs import *
def can_delete(a):
    S,P,H=a
    for k,row in enumerate(a):
        for i in bits(row):
            m=1<<i
            x=(S|P)^(m if k!=2 else 0)
            y=(S|H)^(m if k!=1 else 0)
            if all(x&r or y&t for r,t in TESTS):return True
    return False
def tight(a):
    return not can_delete(a)
def classes(f):
    t=[]
    for line in Path(f).read_text().splitlines():
        r=tuple(map(int,line.split()))
        t.append((r[:3],r[3:]))
    assert len(t)==len(set(t))
    return sorted(t)
def show(t):
    n=lambda a:sum(inventory(a))
    crit={z:tight(z)for r in t for z in r}
    counts=Counter()
    eg={}
    no_shared=Counter()
    sym=Counter()
    for a,b in t:
        number=tuple(sorted((n(a),n(b))))
        allused=crit[a] and crit[b]
        counts[number,allused]+=1
        shared=(a[1]&b[2]|a[2]&b[1]).bit_count()
        if shared==0:no_shared[number]+=1
        if image(a,6)==b:sym[number]+=1
        key=(number,allused)
        v=(shared,0 if image(a,6)==b else 1,len(pairorbit(a,b)),a,b)
        eg[key]=min(eg.get(key,v),v)
    print(counts)
    print('Separate',no_shared)
    print('Half-turn',sym)
    for k,v in sorted(eg.items()):print(k,*v)
    print('Total irreducible',sum(m for (sz,irr),m in counts.items()if irr))
if __name__=='__main__':show(classes(sys.argv[1]))
