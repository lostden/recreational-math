"""Verify the heptomino placements. Python 3.10+, standard library only.
Manas Agarwal with OpenAI Codex. MIT license.
"""
from collections import Counter
def normal(cells):
    a,b=zip(*cells)
    return tuple(sorted((x-min(a),y-min(b))for x,y in cells))
def free(cells):
    return min(normal([(a*x,b*y) if direct else (a*y,b*x) for x,y in cells])
               for a in (-1,1) for b in (-1,1) for direct in (False,True))
def near(cells):
    return {(x+u,y+v) for x,y in cells for u,v in ((0,1),(0,-1),(1,0),(-1,0))}-set(cells)
def shapes():
    r={((0,0),)}
    for _ in range(6):
        r={normal(s+(p,)) for s in r for p in near(s)}
    return {s:free(s) for s in r}
types=shapes()
assert len(types)==760 and len(set(types.values()))==108
def read(s):
    a=s.split('/')
    assert len(set(map(len,a)))==1 and set(''.join(a))<={'#','.'}
    c={(x,y)for y,row in enumerate(a)for x,t in enumerate(row)if t=='#'}
    r={next(iter(c))}
    while near(r)&c:r|=near(r)&c
    assert r==c
    return c
def places(s):
    board=read(s)
    out=Counter()
    for f,kind in types.items():
        a,b=f[0]
        for x,y in board:
            if all((x+u-a,y+v-b)in board for u,v in f):out[kind]+=1
    return out
def verify(parts):
    assert __debug__, "Use Python without -O."
    used=Counter()
    for i,s in enumerate(parts,1):
        z=places(s)
        print(i,len(read(s)),sum(z.values()),s)
        assert max(z.values())==1
        used.update(z)
    assert used==Counter(set(types.values()))
    print(len(parts),'pieces,',sum(s.count('#')for s in parts),'cells,',len(used),'free heptominoes, one of each.')

COVER = (
    '###../.#.../####./...##/...#./...##/...##',
    '##..../.#..../.##.##/..###./.##...',
    '####./#..##/##.../.#...',
    '##..../.##.../..####/...#..',
    '###..../..#####/..#....',
    '.#.../#####/..##./..#..',
    '#######/#...#..',
    '.#.../#####/.#.../.#...',
    '##./.#./###/.#./.#.',
    '###./.###/..##',
    '###./#.##/.##.',
    '###/##./.#./.##',
    '####/#.#./#.#.',
    '###./####/.#..',
    '###/.#./##./.#.',
    '###/##./.##',
    '###/###/#..',
    '####./..###',
    '####/##../#...',
)

EXAMPLES = (
    '###./..#./###./.###/..##',
    '#######../..#...##./.......#./....#.###/...##.#../..#####../..##.....',
    '.####...../.#..##..../.###.#..../##...##.../#.....#.../.....##.../......#.../......###./......#.##/.......##./......##../......#...',
)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    verify(COVER)
    for s,(cells,count) in zip(EXAMPLES,((12,44),(25,65),(31,51)),strict=True):
        p=places(s)
        assert len(read(s))==cells and len(p)==count and max(p.values())==1
        print(f'{cells} cells and {count} different heptominoes.')
