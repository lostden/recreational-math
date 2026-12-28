"""A self-contained lower bound and witness for Z under BC10."""
from collections import Counter
from itertools import permutations,product
Z={(0,0,0),(1,0,0),(1,1,0),(1,2,0),(2,2,0)}
def shift(P,t):
    return frozenset((x+t[0],y+t[1],z+t[2])for x,y,z in P)
def close(P):
    return frozenset(u for x,y,z in P for u in
                     [(x,y,z),(-x,-y,z),(y,x,-z),(-y,-x,-z)])
moves=set()
for i,j,k in permutations(range(3)):
    for a,b,c in product((1,-1),repeat=3):
        p={(a*v[i],b*v[j],c*v[k])for v in Z}
        for x,y,z in p:
            moves.add(shift(p,(-x,-y,-z)))
assert len(moves)==60
def least(A,q):
    opts=(shift(b,q)for b in moves)
    return min(len(close(A|B))for B in opts if A.isdisjoint(B))
counts=Counter()
for A in moves:
    D=close(A)-A
    assert D
    value=max(least(A,q)for q in D)
    assert value>=17
    counts[len(close(A)),value]+=1
print(sorted(counts.items()))
layers=[['255','253','553'],['11.','213','.11'],['443','243','244']]
board={(x-1,y-1,z-1):c for z,h in enumerate(layers)
       for y,row in enumerate(h)for x,c in enumerate(row)if c!='.'}
assert len(board)==25 and close(board)==set(board)
for c in '12345':
    P={v for v,t in board.items()if c==t}
    x,y,z=min(P)
    assert shift(P,(-x,-y,-z))in moves
# This is a 3 x 3 x 3 cube minus the indicated cells.
assert set(product((-1,0,1),repeat=3))-board.keys()=={(-1,1,0),(1,-1,0)}
print('The least odd number for Z under BC10 is five.')
