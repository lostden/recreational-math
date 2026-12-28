"""A standalone short check of the minimum for F. Python 3, no inputs."""
import itertools as it
piece={(0,0,0),(0,1,0),(1,1,0),(1,2,0),(2,1,0)}
# The three horizontal slices from the note, front to back by rows.
layers=[
    ['.1...','..3..','..45.','.655.','..755'],
    ['111..','.333.','.444.','.666.','..777'],
    ['122..','.322.','.42..','..6..','...7.']
]
def shift(p,a):
    return frozenset((x-a[0],y-a[1],z-a[2])for x,y,z in p)
def rotate(p):
    for i,j,k in it.permutations(range(3)):
        for a,b,c in it.product([1,-1],repeat=3):
            yield frozenset((a*v[i],b*v[j],c*v[k])for v in p)
offsets={shift(p,x)for p in rotate(piece)for x in p}
roots={min(tuple(sorted(q))for q in rotate(p))for p in offsets}
assert len(roots)==5
board={(i-2,j-2,h-1):int(x)for h,t in enumerate(layers)
    for j,row in enumerate(t)for i,x in enumerate(row)if x!='.'}
assert len(board)==35 and sorted(board.values())==[i for i in range(1,8)for _ in range(5)]
for i in range(1,8):
    p={q for q,j in board.items()if j==i}
    assert shift(p,min(p)) in offsets
assert all((-x,-y,-z)in board for x,y,z in board)
assert sorted(board[-x,-y,-z]for (x,y,z),j in board.items()if j==1)==[5,7,7,7,7]
print('One tiling with seven copies passes.')
# Use integer coordinates without overflow or wraparound. Every coordinate
# encountered in a search of five tiles is within 20 of the origin.
def index(q):return q[0]+101*q[1]+101**2*q[2]
tiles=[tuple(map(index,p))for p in offsets]
def can(S,r):
    D={-q for q in S}-S
    if not D:return True
    if len(D)>5*r:return False
    q=min(D)
    for a,b,c,d,e in tiles:
        if q+a in S or q+b in S or q+c in S or q+d in S or q+e in S:continue
        t={q+a,q+b,q+c,q+d,q+e}
        if r==1:
            if D<=t and all(-x in t or -x in S for x in t):return True
        elif can(S|t,r-1):return True
    return False
if not __debug__:raise SystemExit('Run without -O')
# Closing early would itself answer a smaller odd order. Searching through
# five copies therefore rules out one, three and five simultaneously.
assert all(not can(set(map(index,p)),4)for p in roots)
print('No solution through five copies. Minimum odd number 7.')
