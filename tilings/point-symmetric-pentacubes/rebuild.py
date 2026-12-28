"""Independent input generator using only quarter turns and elementary translations.
Each slash advances one row. The space moves to the next layer.
"""
from pathlib import Path
def cells(t):
    return frozenset((i,j,k) for i,a in enumerate(t.split())for j,b in enumerate(a.split('/'))for k,c in enumerate(b)if c=='#')
def place(a,q):
    i,j,k=q
    return frozenset((x-i,y-j,z-k)for x,y,z in a)
def normal(a):return place(a,tuple(map(min,zip(*a))))
def rotate(a,both):
    done=set()
    pending=[a]
    if both:pending.append(frozenset((-x,y,z)for x,y,z in a))
    while pending:
        v=pending.pop()
        if v in done:continue
        done.add(v)
        pending.append(frozenset((-y,x,z)for x,y,z in v))
        pending.append(frozenset((x,-z,y)for x,y,z in v))
    return done
def anchored(a,both):
    T={place(r,q) for r in rotate(a,both)for q in r}
    U=set(T)
    roots=[]
    while U:
        x=min(U,key=lambda p:tuple(sorted(p)))
        roots.append(x)
        U-=rotate(x,both)
    return roots,T
def check_shapes():
    import shapes
    with Path('pieces.txt').open('w',encoding='utf8',newline='\n')as out:
        for k,p,G in shapes.catalogue():
            print(k,'one' if G==shapes.rotations else 'both',shapes.palette(p),file=out)
def read():
    for row in Path('pieces.txt').read_text(encoding='utf8').splitlines():
        k,s,t=row.split(' ',2)
        a=cells(t)
        assert len(a)==5
        yield k,a,s=='both'
def write():
    with Path('second.dat').open('w')as f:
        for k,a,both in read():
            R,T=anchored(a,both)
            print(k,len(R),len(T),file=f)
            for v in list(R)+list(T):
                print(*sorted(x+y*101+z*10201 for x,y,z in v),file=f)
if __name__=='__main__':write()
