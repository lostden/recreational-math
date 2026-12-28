"""Recreate the three pentagon SVGs. Standard Python, no packages required."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,math
BLUE,ORANGE,INK="#e4edf4","#efad5e","#152a40"
def xy(u):
    a,b=u
    return (a+b/2,b*math.sqrt(3)/2)
def vertices(s):
    x,y,t=s
    return ((x+t,y+t),(x+1,y),(x,y+1))
def geometry(tiles):
    faces=[];inner=set();edge=set()
    for q,S in tiles:
        line=Counter()
        for cell in S:
            u=tuple(map(xy,vertices(cell)))
            faces.append((q,u))
            for a,b in zip(u,u[1:]+u[:1]):
                line[tuple(sorted([a,b]))]+=1
        for segment,value in line.items():
            (edge if value==1 else inner).add(segment)
    xx,yy=zip(*(p for _,tri in faces for p in tri))
    return faces,sorted(inner),sorted(edge),(min(xx),min(yy),max(xx),max(yy))
def export(folder):
    folder=Path(folder)
    dest=folder/'drawings'
    dest.mkdir(exist_ok=True)
    T=defaultdict(list)
    with (folder/'Manas-Agarwal-Polyiamond-placements.csv').open(encoding='utf8') as f:
        for z in csv.DictReader(f):
            T[z['first'],z['second']].append((z['type'],[tuple(map(int,s.split(','))) for s in z['triangles'].split()]))
    for (a,b),group in T.items():
        faces,inner,edge,(x0,y0,w,h)=geometry(group)
        assert (x0,y0)==(0.,0.)
        def points(u):
            return ' '.join(f'{x:.6f},{y:.6f}'for x,y in u)
        out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.15 -0.15 {w+0.3:.6f} {h+0.3:.6f}" width="1050" height="{round(1050*(h+0.3)/(w+0.3))}">',
              f'<title>Pentagon with {len(group)} pieces. {a} in blue and {b} in orange.</title>',
              '<desc>Manas Agarwal with OpenAI Codex. CC BY 4.0.</desc>']
        for q,v in faces:
            ink=BLUE if q==a else ORANGE
            out.append(f'<polygon points="{points(v)}" fill="{ink}" stroke="{ink}" stroke-width=".008"/>')
        for segs,pen,width in [(inner,'#ffffff','.016'),(edge,INK,'.048')]:
            d=' '.join('M'+points(pair) for pair in segs)
            out.append(f'<path d="{d}" stroke="{pen}" stroke-width="{width}" stroke-linecap="round" fill="none"/>')
        out.append('</svg>')
        (dest/f'F-{a[1]}{b[1]}.svg').write_text('\n'.join(out)+'\n',encoding='utf8')
if __name__=='__main__':
    export(Path(__file__).resolve().parent)
