from gather import *
def adjacent(S):
    return {(x+dx,y+dy,z+dz)for x,y,z in S for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))}-S
def inv(S):return {(-x,-y,-z)for x,y,z in S}
def plus_two(a,p,G):
    S=set(flatten(a))
    A,B=placements(p,G)
    sizes=set(B)
    D={q for t in B for q in t}
    def at(origin):
        x,y,z=origin
        for row in B:
            yield {(x+i,y+j,z+k)for i,j,k in row}
    for q in sorted(adjacent(S)):
        for P in at(q):
            if S&P:continue
            R=inv(P)-P
            assert R
            if len(R)==5:
                if tuple(sorted(shift(t,min(R)) for t in R)) in sizes:yield a+(tuple(sorted(P)),tuple(sorted(R)))
                continue
            if any(shift(x,y) not in D for x in R for y in R):continue
            for Q in at(min(R)):
                if Q&(P|S) or not R<=Q:continue
                if inv(Q)<=P|Q:yield a+(tuple(sorted(P)),tuple(sorted(Q)))
