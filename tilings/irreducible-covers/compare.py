from check import cases
from maxcheck import read

for raw,kept,tri,n in [('squares.out','pentominoes.txt',False,128),
                       ('triangles.out','hexiamonds.txt',True,1)]:
    a=cases(raw,tri)
    assert len(a)==n and a.keys()==cases(kept,tri).keys()
e=read('graphs.out')
assert len(e)==8 and e.keys()==read('pentaedges.txt').keys()
print('All three searches match all 137 listed covers.')
