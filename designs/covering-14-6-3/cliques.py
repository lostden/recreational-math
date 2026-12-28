"""A second check of C(14,6,3) >= 25. Python 3.10+, standard library only.
Usage: python cliques.py other.log    (use the output of tripartite.cpp).

For each possible central link, choose all but four of its higher-degree
neighbors. Look for *simultaneous* compatible choices of their entire links.
This check does not carry exclusions from one type to the next.
"""
import sys
from collections import defaultdict, Counter
from itertools import chain, combinations, groupby, permutations, product

V = range(13)
def require(test):
    if not test:
        raise ValueError("consistency check failed")

def read_catalogue(path):
    for line in open(path):
        s = list(map(int, line.split()))
        require(len(s)==13 and all(0 < u < 1024 for u in s))
        rows = tuple(
            frozenset(i for i in V if s[i] >> j & 1) for j in range(10))
        require(len(set(rows))==10 and all(len(r)==5 for r in rows))
        require(all(any(u in r and v in r for r in rows) for u,v in combinations(V,2)))
        yield rows

def canonical(rows, pivot):
    common = [r for r in rows if pivot in r]
    if len(common)<4:
        return None
    pairs = []
    for order in permutations(common):
        # Canonically ordered membership strings, one per other point.
        item = sorted((tuple(i in r for r in order),i) for i in V if i!=pivot)
        signature, labels = zip(*item)
        pairs.append((signature,labels))
    key = min(s for s,_ in pairs)
    return key, sorted({labels for s,labels in pairs if s==key})

def patterns(links):
    # Make all possible non-common rows on 12 numbered local positions,
    # including all orders of repeated membership strings.
    options = defaultdict(set)
    for L in links:
        for x in V:
            p = canonical(L,x)
            if not p:
                continue
            sig,orders = p
            counts = [len(list(g)) for _,g in groupby(sig)]
            for order in orders:
                groups,lo = [],0
                for size in counts:
                    groups.append(order[lo:lo+size])
                    lo+=size
                for perm in product(*(permutations(g) for g in groups)):
                    code = dict(zip(chain.from_iterable(perm),range(12)))
                    fresh = tuple(sorted(tuple(sorted(code[i] for i in row))
                                         for row in L if x not in row))
                    options[sig].add(fresh)
    return options

def choices(A, all_patterns):
    domains = {}
    for y in V:
        p = canonical(A,y)
        if not p:
            continue
        sig,orders = p
        point = [1<<i for i in orders[0]]
        domains[y] = set()
        for fresh in all_patterns[sig]:
            part = tuple(sorted((1<<y) + sum(point[j] for j in row) for row in fresh))
            domains[y].add(part)
    return domains

def overlap(part,z):
    return tuple(b for b in part if b >> z & 1)

def lookup(D):
    idx = {}
    for y,options in D.items():
        for z in D:
            if y==z:
                continue
            group=defaultdict(set)
            for p in options:
                group[overlap(p,z)].add(p)
            idx[y,z]=group
    return idx

def reduce_local(D):
    # Safe speed-up: a clique member has neighbors in at least |D|-5
    # other parts. Do not eliminate entire catalogue types across centers.
    while True:
        idx = lookup(D)
        changed = False
        for y,options in D.items():
            keep = set()
            for p in options:
                miss=0
                for z in D:
                    if z!=y and overlap(p,z) not in idx[z,y]:
                        miss+=1
                        if miss>4:
                            break
                if miss<=4:
                    keep.add(p)
            changed |= (D[y]!=keep)
            D[y]=keep
        if not changed:
            return idx

def simultaneous(D,idx,needed,chosen):
    if needed==0:
        yield chosen
        return
    if sum(bool(s) for s in D.values())<needed:
        return
    y=min(D,key=lambda v:len(D[v]))
    rest={z:d for z,d in D.items() if y!=z}
    yield from simultaneous(rest,idx,needed,chosen)
    for p in D[y]:
        narrowed={z:d.intersection(idx[z,y].get(overlap(p,z),()))
                  for z,d in rest.items()}
        yield from simultaneous(narrowed,idx,needed-1,chosen.union(p))

def main():
    links=list(read_catalogue(sys.argv[1]))
    require(len(links)==30)
    all_patterns=patterns(links)
    print("Signature types",len(all_patterns),flush=True)
    total=0
    outcomes=Counter()
    triples=[sum(1<<i for i in t) for t in combinations(range(14),3)]
    for i,A in enumerate(links,1):
        D=choices(A,all_patterns)
        n=sum(map(len,D.values()))
        total+=n
        idx=reduce_local(D)
        initial={(1<<13)+sum(1<<i for i in r) for r in A}
        count=0
        for blocks in simultaneous(D,idx,len(D)-4,initial):
            count+=1
            missing=[t for t in triples if all(t&b!=t for b in blocks)]
            outcomes[len(blocks),len(missing)]+=1
            require(len(blocks)>24 or (len(blocks)==24 and missing))
        print("Center",i,"choices",n,"simultaneous",count,flush=True)
    print("Initial choices",total)
    for (b,m),n in sorted(outcomes.items()):
        print(n,"systems with",b,"blocks and",m,"uncovered triples")
    print("All cases excluded.")

if __name__=="__main__":
    main()
