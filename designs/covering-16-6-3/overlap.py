"""Agreement test for C(16,6,3) >= 37. Python 3.10+, standard library.
Usage: python overlap.py links16.txt
Manas Agarwal with OpenAI Codex, 28 December 2026.
"""
import sys
from collections import defaultdict
from itertools import chain, combinations, groupby, permutations, product

V = range(15)
def require(test):
    if not test:
        raise ValueError("consistency check failed")

def read_catalogue(path):
    for line in open(path):
        s = list(map(int, line.split()))
        require(len(s)==15 and all(0 < u < 8192 for u in s))
        rows = tuple(
            frozenset(i for i in V if s[i] >> j & 1) for j in range(13))
        require(len(set(rows))==13 and all(len(r)==5 for r in rows))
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
    # Make all possible non-common rows on 14 numbered local positions,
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
                    code = dict(zip(chain.from_iterable(perm),range(14)))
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


def score(D):
    # A genuine choice must have partners at six OTHER tight neighbors.
    next_lists={}
    for y,choices in D.items():
        a=list(choices)
        hits=[0]*len(a)
        for z,other in D.items():
            if y==z:
                continue
            seen={overlap(q,y) for q in other}
            for j,p in enumerate(a):
                if overlap(p,z) in seen:
                    hits[j]+=1
        next_lists[y]=[p for p,k in zip(a,hits) if k>=6]
    return next_lists

def main():
    links=list(read_catalogue(sys.argv[1]))
    require(len(links)==5)
    all_patterns=patterns(links)
    print("Different membership profiles",len(all_patterns),flush=True)
    for i,A in enumerate(links,1):
        D=choices(A,all_patterns)
        require(len(D)==15)
        print("Center",i,"initial",sum(map(len,D.values())),flush=True)
        for r in range(2):
            D=score(D)
            print("After",r+1,sum(map(len,D.values())),flush=True)
        require(not any(D.values()))
    print("No tight center can have seven other tight points.")

if __name__=="__main__":
    main()
