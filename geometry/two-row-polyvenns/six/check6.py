"""Check a two-row counterexample to Conjecture 5, JoCG 3 (2012), p. 162.
Only Python 3 is needed. The board is embedded, in decimal.
"""
from pathlib import Path

BOARD="""32 40 24 8 12 36 44 47 45 13 28 22 54 62 55 53 61 29 63 30 31 27 25 57 49 17 19 23 3 2 4 0
16 48 56 52 60 58 26 18 50 51 59 43 41 9 11 10 42 34 35 33 37 38 39 46 15 14 6 20 21 7 5 1"""

def walk(cells):
    # Derive the perimeter from the four edges of each unit square.
    edges=set()
    for x,y in cells:
        p=[(x,y),(x+1,y),(x+1,y+1),(x,y+1),(x,y)]
        for a,b in zip(p,p[1:]):
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    succ=dict(edges)
    assert len(succ)==len(edges)
    assert set(succ.values())==set(succ)
    start=min(succ)
    v=succ.pop(start)
    while v!=start:
        v=succ.pop(v)
    assert not succ
    return len(edges)

def verify(words,show=True):
    assert sorted(words)==list(range(64))
    assert words.index(0) in (0,31,32,63)
    perimeters=[]
    for i in range(6):
        cells={(k%32,k//32) for k,v in enumerate(words) if v&(1<<i)}
        assert len(cells)==32
        seen={min(cells)}
        todo=list(seen)
        while todo:
            x,y=todo.pop()
            for t in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
                if t in cells and t not in seen:
                    todo.append(t)
                    seen.add(t)
        assert seen==cells
        length=walk(cells)
        perimeters.append(length)
        left=min(x for x,y in cells)
        right=max(x for x,y in cells)
        for x in range(left,right):
            assert any((x,y) in cells and (x+1,y) in cells for y in range(2))
        if show:
            print('ABCDEF'[i],'columns',left+1,'to',right+1,'area',len(cells),'perimeter',length)
            for y in range(2):
                print(''.join('#' if (x,y) in cells else '.' for x in range(32)))
    return perimeters

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    board=list(map(int,BOARD.split()))
    assert verify(board)==[66]*6
    f=Path(__file__).with_name('trees.txt')
    if f.exists():assert list(map(int,f.read_text().split()))==board
    print('All 64 labels, six connected sets, six simple boundaries and an exterior zero.')
