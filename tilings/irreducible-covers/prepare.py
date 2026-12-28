"""Make the two tables consumed by enumerate.cpp, using check.py."""
from check import *

def write(tri):
    k=5+int(tri)
    anchor=(set(neighbours((0,0),False))|{(0,0)} if not tri else
            {(a*s,b*s)for a,b in [(1,1),(-2,1),(1,-2)]for s in (-1,1)})
    alltypes=table(k,tri)
    assert len(alltypes)==12 and sum(map(len,alltypes.values()))==(94 if tri else 63)
    initial=sorted(alltypes).index(canon(anchor,tri))
    def coords(a):return ' '.join(f'{x} {y}' for x,y in a)
    path=Path('triangles.dat' if tri else 'squares.dat')
    with path.open('w',newline='\n')as f:
        print(k,initial,coords(sorted(anchor)),file=f)
        for j,t in enumerate(sorted(alltypes)):
            for a in alltypes[t]:
                assert connected(set(a),tri)
                print(j,coords(a),file=f)
    print(path,initial,sorted(anchor))
if __name__=='__main__':
    write(False)
    write(True)
