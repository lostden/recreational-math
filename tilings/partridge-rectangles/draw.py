"""Turn the placements into the individual SVG drawings. Standard Python."""
import csv
from collections import defaultdict
from pathlib import Path
INK='#142737'
colors=['#ffffff','#efad5e','#b7cfe3','#adcdb8','#f4dbae','#89b1ce','#e9957c','#dbe7ef','#c7badc']
def dims(n,p,q):
    t=n*(n+1)//2
    return p*t,q*t
def horizontal(k,placement):
    n,p,q=k
    for x,y,s,t in placement:
        w,h=(q*s,p*s) if t else (p*s,q*s)
        yield y,x,w,h,s
def svg(folder):
    D=Path(folder)
    out=D/'drawings'
    out.mkdir(exist_ok=True)
    boards=defaultdict(list)
    with (D/'Manas-Agarwal-Partridge-placements.csv').open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f):
            n,p,q,x,y,s,t=map(int,r.values())
            boards[n,p,q].append((x,y,s,t))
    for key,items in boards.items():
        n,p,q=key
        w,h=dims(n,p,q)
        u=1100/w
        height=h*u
        data=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 1104 {height+4:.6f}" width="1104" height="{round(height+4)}">',
              f'<title>Order {n} Partridge packing of {p} by {q} rectangles</title>',
              '<desc>Manas Agarwal with OpenAI Codex. CC BY 4.0. Each piece is labelled by its scale.</desc>']
        for x,y,a,b,k in horizontal(key,items):
            data.append(f'<rect x="{u*x:.6f}" y="{u*y:.6f}" width="{u*a:.6f}" height="{u*b:.6f}" fill="{colors[k]}" stroke="{INK}" stroke-width="1.65"/>')
            size=min(24,min(a,b)*u*.73)
            data.append(f'<text x="{u*(x+a/2):.6f}" y="{u*(y+b/2)+.32*size:.6f}" font-size="{size:.3f}" font-family="Times New Roman,serif" text-anchor="middle" fill="{INK}">{k}</text>')
        data.append('</svg>')
        (out/f'order-{n}-{p}x{q}.svg').write_text('\n'.join(data)+'\n',encoding='utf8')
if __name__=='__main__':svg(Path(__file__).resolve().parent)
