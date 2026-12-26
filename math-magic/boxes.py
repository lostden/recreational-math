"""Manas Agarwal | Math Magic, July 2014. Construction checked with OpenAI Codex.
Every tuple (x,y,z,s) describes the lower corner and the side of one cube.
Pairwise interval comparisons and integer volume verify the entire packing.
"""
from itertools import combinations

# (side, common box width, slab thicknesses, expected minimum, piece count)
rows=[
 (11,6,[3,2],1,81), (13,8,[4,1],1,411),
 (17,10,[5,2],2,177), (19,12,[4,3],3,153),
 (23,15,[5,3],3,207), (29,20,[5,4],4,249),
 (41,30,[6,5],5,369), (71,56,[8,7],7,681),
 (97,60,[15,12,10],10,465), (137,90,[18,10,10,9],9,1725),
 (223,140,[35,28,20],20,543), (263,180,[45,20,18],18,1185),
 (359,210,[42,42,35,30],30,813), (373,210,[70,42,30,21],21,1101),
 (409,264,[88,33,24],24,1167), (133,84,[28,21],21,153)]

def make(n,q,slabs):
    a=n-q
    assert sum(slabs)==a and q>a>0
    yield (0,0,0,a)
    yield (a,a,a,q-a)
    yield (q,q,q,a)
    for x,b,c in [(0,0,a),(q,a,0)]:
        for s in slabs:
            assert s>0 and q%s==0
            for y in range(b,b+q,s):
                for z in range(c,c+q,s):
                    yield (x,y,z,s)
                    yield (y,z,x,s)
                    yield (z,x,y,s)
            x+=s

def check(n,q,slabs,minimum,num):
    cubes=list(make(n,q,slabs))
    assert len(cubes)==num and min(t[-1] for t in cubes)==minimum
    assert sum(s**3 for x,y,z,s in cubes)==n**3
    for x,y,z,s in cubes:
        assert min(x,y,z)>=0 and max(x,y,z)+s<=n and 0<s<n
    for (x,y,z,s),(i,j,k,t) in combinations(cubes,2):
        assert x+s<=i or y+s<=j or z+s<=k or i+t<=x or j+t<=y or k+t<=z
    print('Checked side',n,'smallest piece',minimum,'count',num)

if __name__=='__main__':
    for row in rows: check(*row)
