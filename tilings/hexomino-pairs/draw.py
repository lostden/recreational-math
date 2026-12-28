"""Draw from the public placements file. Python standard library, 3.10+.
Manas Agarwal with OpenAI Codex. Vector diagrams are CC BY 4.0.
"""
import csv
from pathlib import Path
from collections import defaultdict
def export(folder):
    folder=Path(folder)
    p=folder/'drawings'
    p.mkdir(exist_ok=True)
    rows=defaultdict(list)
    with (folder/'Manas-Agarwal-Hexomino-placements.csv').open(newline='',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            key=(r['table'],int(r['first']),int(r['second']))
            rows[key].append((int(r['shape']),[(int(r[f'x{k}']),int(r[f'y{k}']))for k in range(1,7)]))
    for (t,i,j),board in rows.items():
        w,h=map(lambda a:max(a)+1,zip(*(z for _,P in board for z in P)))
        size=max(3,min(22,1584/w))
        txt=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{(w+0.4)*size:.2f}" height="{(h+0.4)*size:.2f}" viewBox="-.2 -.2 {w+.4} {h+.4}">',
             f'<title>{t} ({i}, {j}), {len(board)} hexominoes. Manas Agarwal with OpenAI Codex</title>',
             '<desc>Blue for the first shape, orange for the second. CC BY 4.0.</desc>',
             '<rect x="-.2" y="-.2" width="100%" height="100%" fill="white"/>']
        path={i:[],j:[]}
        edges=set()
        for q,P in board:
            for x,y in P:
                path[q].append(f'M{x} {y}h1v1h-1Z')
                for a,b,dx,dy,v in [(0,0,-1,0,'v'),(1,0,1,0,'v'),(0,0,0,-1,'h'),(0,1,0,1,'h')]:
                    if (x+dx,y+dy) not in P:edges.add((x+a,y+b,v))
        for q,color in ((i,'#e4edf4'),(j,'#efad5e')):
            txt.append(f'<path fill="{color}" stroke="#fafafa" stroke-width=".025" d="{"".join(path[q])}"/>')
        d=''.join(f'M{x} {y}{v}1' for x,y,v in sorted(edges))
        txt.append(f'<path fill="none" stroke="#152a40" stroke-linecap="round" stroke-width=".076" d="{d}"/>')
        txt.append('</svg>')
        (p/f'{t}-{i:02d}-{j:02d}.svg').write_text('\n'.join(txt)+'\n',encoding='utf8')
    print(len(rows),'drawings')
if __name__=='__main__':export(Path(__file__).resolve().parent)
