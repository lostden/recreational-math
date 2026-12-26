"""Python 3 | Exhaustive cube checks. A tile is a triple (x,y,side).
An old tile remains in the current slice until its upper height is reached.
Run without arguments to verify the impossibility bounds in the note.
"""
from sys import argv
from collections import defaultdict
from functools import lru_cache

def test(n,m):
    faces = []
    @lru_cache(maxsize=400000)
    def extend(h):
        y = min(h)
        if y == n: return [()]
        x = h.index(y)
        ans=[]
        for s in range(m,min(n-m,n-x,n-y)+1):
            if h[x:x+s]!=(y,)*s: break
            if 0<n-y-s<m or 0<n-x-s<m: continue
            for rest in extend(h[:x]+(y+s,)*s+h[x+s:]):
                ans.append(((x,y,s),)+rest)
        return ans
    faces = extend((0,)*n)
    extend.cache_clear()
    print(n,m,len(faces),flush=True)
    which = defaultdict(set)
    for i,f in enumerate(faces):
        for t in f: which[t].add(i)
    @lru_cache(maxsize=400000)
    def search(z,old):
        if z==n:return ()
        rem = dict(old)
        cand = set.intersection(*(which[t] for t in sorted(rem,key=lambda k:len(which[k])))) if rem else range(len(faces))
        for i in cand:
            end = [(t,rem.get(t,z+t[2])) for t in faces[i]]
            if any(h>n or 0<n-h<m for t,h in end):continue
            z1=min(h for t,h in end)
            rest=search(z1,tuple((t,h) for t,h in end if h>z1))
            if rest is not None: return tuple((x,y,z,s) for (x,y,s),h in end if (x,y,s) not in rem)+rest
        return None
    sol=search(0,())
    print('side',n,'min',m,'feasible',sol is not None,search.cache_info(),flush=True)
    search.cache_clear()
    return sol
if __name__=='__main__':
    if argv[1:]:
        for nm in argv[1:]: print(test(*map(int,nm.split(':'))))
    else:
        for n,m in [(7,2),(11,2),(13,2),(17,3),(19,4),(23,4),(29,5),(41,6),(31,5),(37,6)]:
            assert test(n,m) is None
