"""Run python check.py to test the drawings and repeat the dipyramid count."""
from graphs import *
from functools import cache
from math import factorial

root=Path(__file__).resolve().parent

@cache
def solution(no):
    es={22:icosahedron,23:bipyramid,24:cube}[no]()
    rows=(root/f'found{no}.txt').read_text().splitlines()
    out=[]
    for row in rows:
        num,letter,mask=row.split()
        assert int(num)==no
        piece=[es[i]for i in indices(int(mask))]
        assert len(piece)==5 and connected(piece)
        out.append((letter,piece))
    assert sorted(i for i,x in out)==list('ABCDEFGHIJKL')
    assert len({iso(x)for _,x in out})==12
    return out

def check():
    template=None
    for no,board,r in [(22,icosahedron(),6),(23,bipyramid(),3),(24,cube(),12)]:
        rows=solution(no)
        cur={letter:iso(g)for letter,g in rows}
        if template is None:template=cur
        assert cur==template
        for base in range(0,12,r):
            group=rows[base:base+r]
            assert sorted(e for _,g in group for e in g)==board
            if no==22:
                for k in (0,2,4):
                    a,b=group[k:k+2]
                    assert not {v for e in a[1]for v in e}&{v for e in b[1]for v in e}
            if no==24:
                # Detect alternating occurrences A B A B in each circular word.
                labels={e:letter for letter,g in rows for e in g}
                words=[]
                for cycle1 in rings():
                    word=''.join(labels[board[i]]for i in cycle1)
                    words.append(word)
                    for a,b,c,d in combinations(word,4):
                        assert not (a==c and b==d and a!=b)
                print("Cyclic orders on the cube:",' '.join(words))
        print(f'Problem {no}: {12//r} complete board(s), all 12 types exactly once.')
    all_graphs={iso(g)for g in combinations(combinations(range(6),2),5) if connected(g)}
    assert len(all_graphs)==12 and set(template.values())==all_graphs
    return template

def count23(template):
    es=bipyramid()
    name={v:k for k,v in template.items()}
    values={frozenset(g):name[iso(g)] for g in combinations(es,5)if connected(g)}
    triple=Counter()
    orbits=defaultdict(set)
    actions=[]
    for shift in range(5):
        for sign in (-1,1):
            for swap in (0,1):
                p=[(shift+sign*j)%5 for j in range(5)]+[5+swap,6-swap]
                a={e:1<<es.index(edge(p[e[0]],p[e[1]]))for e in es}
                assert len(set(a.values()))==15
                actions.append(a)
    for a in values:
        if es[0] not in a:continue
        tail=sorted(set(es)-a)
        for x in combinations(tail[1:],4):
            b=frozenset([tail[0],*x])
            c=frozenset(tail)-b
            if b in values and c in values:
                piece=frozenset((values[a],values[b],values[c]))
                if len(piece)==3:
                    triple[piece]+=1
                    key=min(tuple(sorted(sum(f[e]for e in group) for group in (a,b,c)))for f in actions)
                    orbits[piece].add(key)
    @cache
    def partition(rem):
        if not rem:return (1,1,1)
        count=n=q=0
        for s,v in triple.items():
            if min(rem) in s and s<=rem:
                a,b,c=partition(rem-s)
                count+=a;n+=v*b;q+=len(orbits[s])*c
        return count,n,q
    q,r,t0=partition(frozenset(template))
    t=len(triple),sum(triple.values()),q,r*factorial(4)
    print("Triple types, labelled one-board tilings, groupings, labelled four-board tilings:",t)
    print("One-board classes and four-board classes:",sum(map(len,orbits.values())),t0)
    print("Orbit counts for single boards by triple:",sorted(Counter(map(len,orbits.values())).items()))
    assert sum(map(len,orbits.values()))==1073 and t0==95176
    assert t==(144,21370,1170,207013440000)

if __name__=='__main__':
    count23(check())
