"""The 65-type piece alone forces at least 254 cells.
This uses only the heptominoes and their one- and two-cell extensions.
Run this module in the directory containing witness.py.
"""
from witness import *
from itertools import combinations

def diagram(a):
    w,h=(max(p)+1 for p in zip(*a))
    return '/'.join(''.join('#' if (x,y) in a else '.' for x in range(w)) for y in range(h))

def extend(pool,used):
    out={}
    seen=set()
    for a in pool:
        for q in near(a):
            s=free(a+(q,))
            if s in seen:continue
            seen.add(s)
            v=places(diagram(s))
            if not(v.keys()&used) and max(v.values())==1:
                out[s]=set(v)
    return out

def lists():
    fixed=EXAMPLES[1]
    used=places(fixed)
    assert max(used.values())==1 and len(used)==65
    remaining=set(types.values())-set(used)
    eight=extend(remaining,set(used))
    assert not extend(eight,set(used))
    choices={}
    for a,t in sorted(eight.items(),key=lambda item:(-len(item[1]),item[0])):
        choices.setdefault(frozenset(t),a)
    options=list(choices)
    rows=[diagram(choices[K]) for K in options]
    return [set(s) for s in options],rows,len(eight)

def minimum():
    options,rows,count=lists()
    print(count,"compatible eight-cell shapes,",len(options),"lists.")
    answer=25+7*43
    selected=[]
    for i in range(1<<len(options)):
        chosen=[k for k in range(len(options)) if i>>k&1]
        occupied=set().union(*(options[k] for k in chosen))
        if len(occupied)!=sum(len(options[k]) for k in chosen):continue
        val=25+8*len(chosen)+7*(43-len(occupied))
        if val<answer:answer=val;selected=chosen
    print("Minimum",answer,"choosing",selected)
    return answer,selected,options,rows

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    cost,sel,options,rows=minimum()
    for i,(t,v) in enumerate(zip(options,rows)):
        conflict=[j for j,a in enumerate(options)if j!=i and a&t]
        print(i,v,len(t),conflict)
    assert cost==254
