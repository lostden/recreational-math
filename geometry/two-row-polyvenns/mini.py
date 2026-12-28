import itertools
def connected(p,bit):
    active={k for k,x in enumerate(p) if x&bit}
    s=[active.pop()]
    while s:
        k=s.pop()
        for v in (k^1,k+2,k-2):
            if v in active:
                active.remove(v);s.append(v)
    return not active
for n in (2,3):
    m=1<<n
    grids=[p for p in itertools.permutations(range(m)) if all(connected(p,1<<i) for i in range(n))]
    from math import factorial
    from collections import Counter
    print(n,len(grids),len(grids)//(factorial(n)*4),Counter(p.index(0) for p in grids))
