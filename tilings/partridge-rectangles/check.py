"""Verify the finite case list and the rectangular tilings. Python 3.10+.
Manas Agarwal with OpenAI Codex. No third-party packages.
Run with both supplied CSVs. To repeat all searches as well, either provide
the executable paths as two arguments or pass the paths of two fresh logs.
"""
import csv,math,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path
D=Path(__file__).resolve().parent
def records(name):
    path=D/("Manas-Agarwal-Partridge-"+name+".csv")
    with path.open(encoding="utf-8",newline="")as f:
        return list(csv.DictReader(f))
def key(row):
    return tuple(int(row[k]) for k in ('order','long','short'))
def expected():
    # All reduced ratios allowed by the slice argument.
    return {(n,p,q)for n in range(2,8)for p in range(1,n*(n+1)//2+1)
                     for q in range(1,p+1)if math.gcd(p,q)==1}
def check(n,p,q,rect):
    t=n*(n+1)//2
    w,h=t*q,t*p
    counts=Counter()
    cells=set()
    for x,y,k,turn in rect:
        assert 1<=k<=n and turn in (0,1)
        counts[k]+=1
        dx,dy=((p*k,q*k)if turn else(q*k,p*k))
        assert 0<=x<=w-dx and 0<=y<=h-dy
        for a in range(x,x+dx):
            for b in range(y,y+dy):
                assert (a,b) not in cells
                cells.add((a,b))
    assert counts=={k:k for k in range(1,n+1)}
    assert len(cells)==w*h
    return len(cells)
def read_boards():
    by=defaultdict(list)
    for row in records("placements"):
        by[key(row)].append(tuple(int(row[z]) for z in ('x','y','size','turned')))
    return by
def readlog(text):
    answers={};boards={}
    for line in text.splitlines():
        if not line.strip():continue
        kind,u,v,w,*xs=line.split()
        k=(int(u),int(v),int(w))
        if kind=='BOARD':
            assert k not in boards and answers[k][0]=='YES'
            boards[k]=[tuple(map(int,a.split(','))) for a in xs]
            check(*k,boards[k])
        else:
            assert kind in ('YES','NO')and k not in answers
            answers[k]=(kind,int(xs[0]))
    assert {k for k,(v,_) in answers.items()if v=='YES'}==set(boards)
    return answers,boards
def validate():
    if not __debug__:raise SystemExit('Run without -O to enable checks.')
    rows=records('cases')
    result={key(r):r['answer'] for r in rows}
    assert len(result)==len(rows)==502 and set(result)==expected()
    assert set(result.values())=={'YES','NO'}
    pos={k for k,a in result.items() if a=='YES'}
    assert pos=={(6,3,1),(7,2,1),(7,3,1),(7,3,2),(7,4,1),(7,4,3),(7,8,3)}
    by=read_boards()
    assert set(by)==pos|{(8,1,1)}
    area=sum(check(*k,rect)for k,rect in by.items())
    print('Case list complete.',len(result),'cases,',len(pos),'positive,',len(result)-len(pos),'negative.')
    print('Verified',len(by),'tilings,',sum(len(x)for x in by.values()),'pieces,',area,'unit cells.')
    print('Negative entries require the exhaustive searches described in the note.')
    for name in sys.argv[1:]:
        prog=Path(name).resolve()
        if prog.suffix in ('.log','.txt'):
            out=prog.read_text(encoding='utf8')
        else:
            out=''
            for n in range(2,8):
                print('Running',prog.name,n,flush=True)
                out+=subprocess.check_output([str(prog),str(n)],text=True)
        fresh,boards=readlog(out)
        assert {k:r[0]for k,r in fresh.items()}==result
        print(prog.name,'confirmed all 502 answers and all seven positive witnesses')
if __name__=='__main__':validate()
