"""Check the diagrams by all proper rotations and exact cell sets. Python 3.10+."""
from pathlib import Path
from collections import Counter
from itertools import permutations,product,combinations
root=Path(__file__).resolve().parent
models={
    'G':'011 012 100 101 111',
    "G'":'000 001 011 111 112',
    'R':'000 001 011 012 101'
}
def shift(t):
    lo=tuple(map(min,zip(*t)))
    return tuple(sorted(tuple(a-b for a,b in zip(p,lo))for p in t))
def turns(s,opposite=False):
    poly=[tuple(map(int,c))for c in s.split()]
    for order in permutations(range(3)):
        parity=sum(i>j for i,j in combinations(order,2))%2
        for signs in product([-1,1],repeat=3):
            if (-1)**(parity+opposite)!=signs[0]*signs[1]*signs[2]:continue
            yield shift([tuple(c[i]*v for i,v in zip(order,signs))for c in poly])
proper={k:set(turns(v))for k,v in models.items()}
def load(file):
    first,*rest=(root/(file+'.txt')).read_text().splitlines()
    rows=[]
    for line in rest:
        k,*s=line.split()
        t=tuple(tuple(map(int,q.split(',')))for q in s)
        assert len(t)==5 and all(len(p)==3 for p in t)
        assert shift(t)in proper[k],(file,len(rows)+1,k)
        rows.append((k,t))
    return tuple(map(int,first.split())),rows
def verify(d,rows,counts):
    cells=[p for k,t in rows for p in t]
    assert sorted(cells)==list(product(*(range(s)for s in d)))
    assert Counter(k for k,t in rows)==counts
    print(d,len(rows),counts,'OK')
def check():
    assert proper["G'"]==set(turns(models['G'],True))
    assert proper["G'"].isdisjoint(proper['G'])
    assert set(turns(models['R'],True)).isdisjoint(proper['R'])
    for k,t in proper.items():
        assert len(t)==(24 if k=='R'else 12)
        for r in t:assert len({(x%2,y%2,z%2)for x,y,z in r})==5
    for tag,d,counts in [
        ('GR77',(5,7,11),{'G':16,'R':61}),
        ('GprimeR81',(5,9,9),{"G'":21,'R':60}),
        ('GR54',(5,6,9),{'G':12,'R':42}),
        ('GprimeR40',(2,10,10),{"G'":18,'R':22}),
        ('GprimeR91',(5,7,13),{"G'":19,'R':72}),
        ('R133',(5,7,19),{'R':133})]:
        dims,rows=load(tag)
        assert dims==d
        verify(d,rows,counts)
    for ids,counts in [((10,41),{"G'":1,'R':132}),((56,105),{'G':2,'R':131})]:
        indices,replacements=load('trade'+str(ids[0]))
        assert indices==ids and len(replacements)==2
        new=rows.copy()
        for i,r in zip(ids,replacements):new[i-1]=r
        verify(d,new,counts)
    for limit,num in [(77,128),(81,135)]:
        left=[]
        n=0
        for a in range(1,5*limit,2):
            for b in range(a,5*limit//a+1,2):
                for c in range(b,5*limit//(a*b)+1,2):
                    if a*b*c%5 or a*b*c>=5*limit:continue
                    n+=1
                    if (a+1)*(b+1)*(c+1)//8<=a*b*c//5:left.append((a,b,c))
        assert n==num and len(left)==(6 if limit==77 else 7)
        print(n,'triples below',limit,'leave',left)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    check()
