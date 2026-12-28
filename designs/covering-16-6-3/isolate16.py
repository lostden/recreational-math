"""Check every labeled incidence list against the five displayed examples.

Usage: python isolate16.py links16.txt dual.log
Both files contain one list of 15 integer support masks per line.
Python 3.10 or later. No external libraries.

Manas Agarwal with OpenAI Codex, 28 December 2026.
"""
from collections import Counter
from itertools import combinations
import sys

def members(path):
    for line in open(path):
        a = tuple(map(int, line.split()))
        if len(a)!=15 or any(x<=0 or x>=8192 for x in a):
            raise ValueError("bad mask list")
        yield a

def check(a):
    rows = [tuple(i for i,m in enumerate(a) if m>>j & 1) for j in range(13)]
    if len(set(rows))!=13 or any(len(r)!=5 for r in rows):
        raise ValueError("check row size and distinctness")
    if any(not (x&y) for x,y in combinations(a,2)):
        raise ValueError("uncovered pair")

def signatures(a):
    return [(x.bit_count(),tuple(sorted((y.bit_count(),(x&y).bit_count())
                                        for i,y in enumerate(a) if i!=j)))
            for j,x in enumerate(a)]

def same(a,b,sa,sb):
    """Match columns and compare the complete multiset of projected rows."""
    possible = [[j for j,v in enumerate(sb) if u==v] for u in sa]
    order = sorted(range(15),key=lambda i:len(possible[i]))
    projection = []
    rows = [0]*13
    for k,i in enumerate(order):
        rows = [r|(((a[i]>>j)&1)<<k) for j,r in enumerate(rows)]
        projection.append(sorted(rows))
    def match(k,free,prev):
        if k==15:
            return True
        i=order[k]
        for h in possible[i]:
            if h not in free:
                continue
            img=[r|(((b[h]>>j)&1)<<k) for j,r in enumerate(prev)]
            if sorted(img)==projection[k] and match(k+1,free-{h},img):
                return True
        return False
    return match(0,set(range(15)),[0]*13)

def main():
    reps=list(members(sys.argv[1]))
    patterns=[signatures(b) for b in reps]
    if len(reps)!=5:
        raise ValueError("expected five examples")
    index={}
    for j,b in enumerate(reps):
        check(b)
        key=tuple(sorted(patterns[j]))
        if key in index:
            raise ValueError("the five representatives should have different signatures")
        index[key]=j
    counts=Counter()
    for a in members(sys.argv[2]):
        check(a)
        sa=signatures(a)
        j=index[tuple(sorted(sa))]
        if not same(a,reps[j],sa,patterns[j]):
            raise ValueError("additional type found")
        counts[j]+=1
    print("Labeled links",sum(counts.values()))
    for j in range(len(reps)):
        print("Type",j+1,"occurrences",counts[j])
    if len(counts)!=5 or sum(counts.values())!=22100:
        raise ValueError("unexpected catalogue size")

if __name__=="__main__":
    main()
