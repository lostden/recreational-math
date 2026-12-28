"""Four-base check. Manas Agarwal with OpenAI Codex. Python 3.10+.
Run 'python audit.py' in a folder with the two search logs branch50.txt
and sweep50.txt. Optional third file quick20.txt is the output of ./sweep 20.
Verifies case coverage, the subdivision counts by inclusion-exclusion,
a shorter CRT sweep, and all solutions up to 10^8 by generating palindromes.
Use the C++ programs to repeat the full computation.
"""
from itertools import combinations
from collections import defaultdict
from pathlib import Path
from math import lcm, prod
from sys import argv

def digits(v,b):
    r=[]
    while v:
        v,u=divmod(v,b)
        r.append(u)
    return r

def pal(v,b):
    a=digits(v,b)
    return a==a[::-1]

def flip(m,b,k):
    v=0
    for j in range(k):
        m,z=divmod(m,b)
        v=v*b+z
    return v

def direct(limit=10**8):
    # Make all palindromes from their first half and compare the nine lists.
    found=defaultdict(set)
    for b in range(2,11):
        for count in range(1,len(digits(limit-1,b))+1):
            k=count//2
            for prefix in range(b**((count-1)//2),b**(count-k)):
                n=prefix*b**k+flip(prefix//(b if count%2 else 1),b,k)
                if n>=limit:
                    break
                if n>=10:
                    found[n].add(b)
    return {n:tuple(sorted(b)) for n,b in found.items() if len(b)>=4}

def batches(q,limit):
    bounds={11,limit}
    for b in q:
        p=b
        while p<limit:
            if p>11:
                bounds.add(p)
            p*=b
    endpoints=sorted(bounds)
    for A,B in zip(endpoints,endpoints[1:]):
        lengths=[len(digits(A,b)) for b in q]
        E=lcm(*(b+1 for b,d in zip(q,lengths) if not d%2))
        if any(E%b==0 for b in q):
            continue
        widths=[b**d for b,d in zip(q,lengths)]
        used=[0]*4
        M=1
        while True:
            j=widths.index(max(widths))
            if 2*M>=widths[j] or used[j]*2>=lengths[j]:
                break
            M*=q[j]
            widths[j]//=q[j]
            used[j]+=1
        yield A,B,widths,used,M

def expected(q,e=50):
    count=0
    for A,B,widths,_,_ in batches(q,10**e):
        count+=1
        for k in range(1,5):
            for group in combinations(widths,k):
                m=lcm(*group)
                count+=(-1)**(k+1)*((B-1)//m-A//m)
    return count

def independent(q):
    # Rebuild the CRT solution independently on each interval, without
    # the incremental residues, shifted origin or quick digit tests.
    num=hits=0
    for A,B,w,u,M in batches(q,10**20):
        cuts=sorted({A,B}.union(*(range((A//m+1)*m,B,m) for m in w)))
        weights=[]
        for b,d in zip(q,u):
            m=b**d
            a=M//m
            weights.append(a*pow(a,-1,m) if m>1 else 0)
        for lo,hi in zip(cuts,cuts[1:]):
            r=sum(v*flip(lo//m,b,d) for v,m,b,d in zip(weights,w,q,u))
            for n in range(lo+(r-lo)%M,hi,M):
                num+=1
                hits+=all(pal(n,b) for b in q)
    return num,hits

def parse(path,exponent):
    lines=Path(path).read_text().splitlines()
    assert f'10^{exponent}.' in lines[0] and 'Part 0 of 1' in lines[0]
    results,found={},set()
    for s in lines[1:-1]:
        z=s.split()
        if z[0]=='found':
            found.add((int(z[1]),tuple(sorted(map(int,z[3:7])))))
            continue
        assert z[0]=='bases'
        bases=tuple(map(int,z[1:5]))
        assert bases not in results
        results[bases]=dict(zip(z[5:-2:2],map(int,z[6:-2:2])))
    assert lines[-1]==f'done {len(results)} sets'
    assert sum(r['hits'] for r in results.values())==len(found)
    return results,found

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O.')
    bfile,sfile=(argv[1:3] if len(argv)>2 else ('branch50.txt','sweep50.txt'))
    branch,h1=parse(bfile,50)
    sweep,h2=parse(sfile,50)
    cases=set(combinations(range(2,11),4))
    easy={q for q in cases if lcm(*q)==prod(q)}
    assert set(branch)==cases-easy and {tuple(sorted(q)) for q in sweep}==easy
    assert len(branch)==120 and len(sweep)==6
    known={121:(3,7,8,10),373:(4,8,9,10),786435:(2,4,7,8)}
    assert direct()==known and h1|h2==set(known.items())
    for n,bases in known.items():
        assert tuple(b for b in range(2,11) if pal(n,b))==bases
    quick=Path('quick20.txt')
    small=parse(quick,20)[0] if quick.exists() else {}
    for q,row in sweep.items():
        assert row['intervals']==expected(q)
        c,h=independent(q)
        assert h==0
        if small:
            assert small[q]['candidates']==c and small[q]['intervals']==expected(q,20)
        print(q,row['intervals'],'intervals, independent candidates below 10^20',c)
    for label,table in [('branch',branch),('sweep',sweep)]:
        print(label,{k:sum(row[k] for row in table.values()) for k in next(iter(table.values()))})
    print('All 126 sets accounted for and all cross-checks passed.')
