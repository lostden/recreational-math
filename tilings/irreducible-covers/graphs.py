"""Classification of connected simple graphs with five edges."""
from collections import Counter,defaultdict
from itertools import combinations, permutations
from pathlib import Path
import sys

def edge(a,b):
    assert a!=b
    return min(a,b),max(a,b)

def connected(es):
    vs=set(es[0])
    while True:
        old=len(vs)
        for a,b in es:
            if a in vs or b in vs:vs.update([a,b])
        if len(vs)==old:return all(x in vs for e in es for x in e)

def signature(es):
    d=Counter(x for e in es for x in e)
    return tuple(sorted(10*min(d[x],d[y])+max(d[x],d[y])for x,y in es))

def iso(es):
    d=Counter(x for e in es for x in e)
    deg=sorted(d.values())
    vs=list(d)
    return min(tuple(sorted(edge(f[x],f[y])for x,y in es))
               for vs1 in permutations(vs) if [d[x]for x in vs1]==deg
               for f in [dict(zip(vs1,range(len(vs))))])

def classes():
    groups={}
    for es in combinations(combinations(range(6),2),5):
        if not connected(es):continue
        sig=signature(es)
        a=iso(es)
        assert groups.setdefault(sig,a)==a
    assert len(groups)==len(set(groups.values()))==12
    return dict(sorted(groups.items()))
