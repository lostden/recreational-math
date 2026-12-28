"""Enumerate the 23 free pentacubes and make origin-fixed placements."""
import itertools as it
from pathlib import Path
def sign(p):
    return (-1)**sum(x>y for i,x in enumerate(p)for y in p[i+1:])
rotations=[]
mirrors=[]
for p in it.permutations(range(3)):
    for i,j,k in it.product((-1,1),repeat=3):
        group=rotations if sign(p)*i*j*k==1 else mirrors
        group.append(tuple(zip((i,j,k),p)))
allops=rotations+mirrors
def op(q,g):return tuple(s*q[a]for s,a in g)
def shift(q,t):return tuple(a-b for a,b in zip(q,t))
def norm(a):
    t=tuple(map(min,zip(*a)))
    return tuple(sorted(shift(q,t)for q in a))
def images(a,G):return {norm([op(q,g)for q in a])for g in G}
def canonical(a):return min(images(a,allops))
def family(n=5):
    a={((0,0,0),)}
    for k in range(1,n):
        b=set()
        for p in a:
            for q in p:
                for i,s in it.product(range(3),(-1,1)):
                    r=tuple(x+s*(i==j)for j,x in enumerate(q))
                    if r not in p:b.add(canonical((*p,r)))
        a=b
    return sorted(a)
def box(a):return tuple(max(t)+1 for t in zip(*a))
def plain(s):
    return canonical([(i,j,0) for j,r in enumerate(s.split('/'))for i,x in enumerate(r) if x=='#'])
flat={'F':'.##/##./.#.','I':'#####','L':'####/#...','P':'###/##.','N':'##../.###',
       'U':'#.#/###','V':'###/#../#..','T':'###/.#./.#.','W':'#../##./.##',
       'X':'.#./###/.#.','Y':'####/.#..','Z':'##./.#./.##'}
names={plain(s):k for k,s in flat.items()}
def palette(a):
    X,Y,Z=box(a)
    return '  '.join('/'.join(''.join('#' if (x,y,z) in a else '.'for z in range(Z))for y in range(Y)) for x in range(X))
def pack(p):return p[0]+81*p[1]+81**2*p[2]
def unpack(t):
    x=(t+40)%81-40
    t=(t-x)//81
    y=(t+40)%81-40
    return x,y,(t-y)//81
def catalogue():
    a=family()
    assert len(a)==23
    for i,p in enumerate(a):
        ach=images(p,rotations)==images(p,allops)
        k=names.get(p,'P%02d'%(i+1))
        yield k,p,allops if ach else rotations
        if not ach:yield k+'m',p,allops
def placements(p,G):
    allsets=set()
    for a in images(p,G):
        for t in a:
            allsets.add(tuple(sorted(shift(q,t) for q in a)))
    roots={min(tuple(sorted(op(q,g)for q in b))for g in G) for b in allsets}
    return sorted(roots),sorted(allsets)
if __name__=='__main__':
    with Path('tiles.dat').open('w')as f:
        for k,p,G in catalogue():
            a,b=placements(p,G)
            print(k,'both' if k.endswith('m')else 'fixed' if G==rotations else 'achiral',len(a),len(b),palette(p))
            print(k,len(a),len(b),file=f)
            for r in a+b:print(*sorted(map(pack,r)),file=f)
