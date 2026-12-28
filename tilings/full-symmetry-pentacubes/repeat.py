"""Recompute the finite exclusions. No previous solver verdicts are reused."""
import argparse,csv,subprocess,sys,tempfile
from collections import Counter
from pathlib import Path
from boards import home,minima,problems,process,check_answers,records
def reference():
    with (home/'orders.csv').open() as f:
        ref={(r['key'],int(r['pieces'])):tuple(int(r[k]) for k in ['supported','checkerboard','local','nodes','cutoffs','solutions']) for r in csv.DictReader(f)}
    assert set(k for k,n in ref)==set(records)
    for k in records:
        ns=sorted(n for u,n in ref if u==k)
        assert ns==list(range(1,ns[-1]+1,2))
        if k in minima:assert ns[-1]==minima[k]-2
    p=list(problems([home/'hard-cases.txt']))
    assert len(set(p))==len(p)
    seen=Counter((k,n)for k,n,_ in p)
    assert seen==Counter({w:r[4] for w,r in ref.items()if r[4]})
    assert not any(r[5]for r in ref.values())
    print('Reference totals agree for',len(ref),'orders and',len(p),'remaining covers.',flush=True)
    return ref
def regenerate(k,lo,hi,cap,ref,options,solver):
    exe='support' if k=='P22' else 'allshapes'
    if sys.platform=='win32':exe+='.exe'
    binary=home/exe
    if not binary.is_file():raise SystemExit('Compile '+exe+' first.')
    print('Enumerating',k,lo,hi,flush=True)
    expected=set(range(lo,hi+1,2))
    args=[str(binary),str(hi),str(lo),str(cap)]+([] if k=='P22' else [k])
    with tempfile.TemporaryDirectory() as path:
        logfile=Path(path)/'enumeration.log'
        with open(logfile,'w')as stream:
            out=subprocess.run(args,cwd=home,stdout=subprocess.PIPE,stderr=stream,check=True,text=True)
        assert not out.stdout,('unexpected solution',out.stdout)
        stats={}
        for row in logfile.read_text().splitlines():
            a=row.split()
            if 'supported' not in a:continue
            if k!='P22':
                assert a[0]==k;a=a[1:]
            n=int(a[0])
            assert n not in stats and a[1::2]==['supported','parity','local','calls','limited','solutions']
            stats[n]=tuple(map(int,a[2::2]))
            assert stats[n][:3]==ref[k,n][:3],(k,n,stats[n],ref[k,n])
            assert stats[n][-1]==0
        assert set(stats)==expected
        remaining=list(problems([logfile]))
        assert all(t==k for t,_,_ in remaining)
        assert len(set(remaining))==len(remaining)
        assert Counter(n for _,n,_ in remaining)==Counter({n:v[4]for n,v in stats.items()if v[4]})
        print('Counts agree. Rechecking',len(remaining),'remaining boards.',flush=True)
        process([logfile],solver,options)
    print('Verified through',k,hi,'starting at',lo,flush=True)
def main():
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser()
    parser.add_argument('which',nargs='?',default='witnesses',help='witnesses, minima, others, all, saved, or a single key')
    parser.add_argument('--lo',type=int,default=1)
    parser.add_argument('--hi',type=int)
    parser.add_argument('--nodes',type=int,default=1250000,help='switch from direct search to SAT after this many nodes')
    parser.add_argument('--conflicts',type=int,default=0,help='0 means no SAT limit. Any cutoff aborts the run')
    parser.add_argument('--solver',default='cadical195')
    p=parser.parse_args()
    check_answers()
    ref=reference()
    if p.which=='witnesses':return
    if p.which=='saved':
        process([home/'hard-cases.txt'],p.solver,p.conflicts)
        return
    assert p.lo>=1 and p.lo%2==1 and p.nodes>0 and p.conflicts>=0
    cases={'minima':list(minima),'others':[k for k in records if k not in minima],'all':list(records)}
    if p.which not in cases and p.which not in records:parser.error('Unrecognized key')
    chosen=cases.get(p.which,[p.which])
    for k in chosen:
        end=max(n for u,n in ref if u==k)
        if p.hi is not None:
            assert p.hi%2==1 and p.lo<=p.hi
            end=min(end,p.hi)
        if end>=p.lo:regenerate(k,p.lo,end,p.nodes,ref,p.conflicts,p.solver)
if __name__=='__main__':main()
