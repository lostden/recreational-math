"""Check the two examples and their deletion witnesses. No packages needed."""
from itertools import product
import sys
def opposite(x):
    return int(f'{x:049b}'[::-1],2)
small=(1107330048,144070384222305,52776560230400)
large=(1107330048,3332895883361,123145369419776)
def allwins():
    for i,j in product(range(7),repeat=2):
        for u,v in ((0,1),(1,0),(1,1),(1,-1)):
            if not (0<=i+4*u<7 and 0<=j+4*v<7):continue
            L=[(i+u*k)*7+j+v*k for k in range(5)]
            for w in ('PPCPP','PCPCP','PCCCP'):yield L,w
wins=list(allwins())
assert len(wins)==180
def name(i):return chr(65+i%7)+str(1+i//7)
def label(side,i):
    return next((l for l,m in zip('SPH',side) if m>>i&1),'.')
def unblocked(side,omit=-1):
    for L,w in wins:
        if all(q==omit or label(side,q) in ('.','H' if x=='P'else'P') for q,x in zip(L,w)):
            yield name(L[0])+name(L[-1]),w
def verify(red):
    yellow=tuple(map(opposite,red))
    for a in (red,yellow):
        s,p,h=a
        assert not (s&p | s&h | p&h)
        assert tuple(z.bit_count()for z in a)==(4,10,3+(red==large))
        assert not list(unblocked(a))
        for i in range(49):
            if label(a,i)!='.':assert list(unblocked(a,i))
    assert not ((red[0]|red[1]|red[2])&(yellow[0]|yellow[1]|yellow[2]))
    print('Pieces per color',sum(m.bit_count()for m in red))
    for i in range(7):
        print(' '.join(label(red,q) if label(red,q)!='.'else label(yellow,q).lower()for q in range(7*i,7*i+7)))
    for q in range(49):
        if label(red,q)=='.':continue
        sol=list(unblocked(red,q))
        print(name(q),label(red,q),'releases',len(sol),'pattern(s), e.g.',*sol[0])
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    for r in (small,large):verify(r)
    print('Checked both positions and all 70 single-piece deletions.')
