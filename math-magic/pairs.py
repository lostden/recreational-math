"""Exhaustive test for rectangles made from connected 4-by-4 plus 7-by-7 pairs.
Python 3.9 or later, no external dependencies. Corner contacts count by default.
"""
from math import isqrt
from time import perf_counter


def feasible(w):
    return (2*w % 7)*65 <= 4*w and (3*w % 4)*65 <= 7*w

def matching(squares,points):
    small = [p for p in squares if p[2] == 4]
    large = [p for p in squares if p[2] == 7]
    def adjacent(p,q):
        x,y,s = p
        u,v,t = q
        dx = min(x+s,u+t) - max(x,u)
        dy = min(y+s,v+t) - max(y,v)
        return min(dx,dy) == 0 and (points or max(dx,dy)>0)
    edges = [[i for i,q in enumerate(large) if adjacent(p,q)] for p in small]
    owners = {}
    def augment(j,seen):
        for i in edges[j]:
            if i not in seen:
                seen.add(i)
                if i not in owners or augment(owners[i],seen):
                    owners[i]=j
                    return True
        return False
    return all(augment(j,set()) for j in sorted(range(len(small)),key=lambda j:len(edges[j])))

def solve(w,h,points=True):
    n = w*h//65
    ok = {4*i+7*j for i in range(h//4+1) for j in range(h//7+1)}
    stack = []
    nodes = 0
    edges = []
    def extend(j, seen, owners):
        for i in edges[j]:
            if i not in seen:
                seen.add(i)
                if i not in owners or extend(owners[i],seen,owners):
                    owners[i] = j
                    return True
        return False
    def search(sky,little,big,lower,oldowners):
        nonlocal nodes
        nodes += 1
        y = min(sky)
        owners = oldowners
        # Newly closed squares must already admit distinct partners among
        # the squares placed so far. Match the two directions independently.
        if y > lower:
            owners = oldowners.copy()
            for j in range(len(stack)-1,-1,-1):
                _,v,t = stack[j]
                if v+7 < lower:
                    break
                if lower <= v+t < y and not extend(j,set(),owners):
                    return
        if y == h:
            if matching(stack,points):
                return stack[:]
            return
        x = sky.index(y)
        z = x+1
        while z<w and sky[z] == y:
            z += 1
        for s in (4,7):
            if (s == 4 and not little) or (s == 7 and not big): continue
            if z-x-s not in ok or h-y-s not in ok: continue
            links = []
            for i in range(len(stack)-1,-1,-1):
                u,v,t=stack[i]
                if v+7 < y: break
                if s==t: continue
                if (v+t==y and u<x+s+points and x<u+t+points) or (v+t>y and (u+t==x or x+s==u)):
                    links.append(i)
                    edges[i].append(len(stack))
            stack.append((x,y,s))
            edges.append(links)
            ans = search(sky[:x]+[y+s]*s+sky[x+s:], little-(s==4),big-(s==7),y,owners)
            stack.pop()
            edges.pop()
            for i in links:
                edges[i].pop()
            if ans:
                return ans
    ans=search([0]*w,n,n,0,{})
    return ans,nodes

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=167)
    parser.add_argument('--edges-only', action='store_true')
    args = parser.parse_args()
    count = total = 0
    for n in range(1,args.limit+1):
        for w in range(1,isqrt(n*65)+1):
            h,r = divmod(n*65,w)
            if r or not feasible(w) or not feasible(h): continue
            if (w%4 and h%7) or (w%7 and h%4): continue
            t = perf_counter()
            ans, nodes = solve(w,h,not args.edges_only)
            count += 1
            total += nodes
            print(f'{n:3} pairs {w:4} x {h:4}   {nodes:9} nodes  {perf_counter()-t:.3f}s', flush=True)
            if ans:
                print('Found a tiling', ans)
                raise SystemExit
    print(f'No solutions through {args.limit} pairs. {count} dimension pairs searched. {total} nodes.')
