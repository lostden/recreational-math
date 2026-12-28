"""Reproduce the main tables after building the C++20 programs."""
import csv,subprocess,sys
from pathlib import Path
from types3 import groups,group
from auditall import table
def program(name):
    return str(Path(name+('.exe' if sys.platform=='win32'else '')).resolve())
def run(cmd,out=None,err=None):
    print('Running',*cmd,flush=True)
    with open(out,'wb')if out else open('progress.txt','ab')as f:
        with open(err,'wb')if err else open('progress.txt','ab')as g:
            subprocess.run(cmd,stdout=f,stderr=g,check=True)
def lower():
    run([program('exclude')],'new-lower.txt','lower-progress.txt')
    d={(g,k):int(n) for g,k,n,t,*_ in map(str.split,open('new-lower.txt')) if t=='none'}
    expected={k:(v-2 if v else 9)for k,v in table().items() if len(group(k[0]))>2 and v!=1}
    assert d==expected and len(d)==714
    print('All 714 nontrivial lower bounds for groups of order above two agree.')
def large():
    wanted=','.join(k for k in groups if len(group(k))>2)
    run([program('all'),wanted,'*','9','50000000000','0'],'new-first.txt','new-progress.txt')
    got={(g,k,n):t for g,k,n,t,*_ in map(str.split,open('new-progress.txt'))}
    expect={(g,k,n):v for g,k,n,v,c in list(csv.reader(open('effort.csv')))[1:]}
    assert got==expect
    subprocess.run([sys.executable,'auditall.py','new-first.txt'],check=True)
def twofold():
    # Each program searches increasing odd sizes and stops only after
    # enumerating every tiling at the first size with a solution.
    G=['E4','F5','B6','C4']
    run([program('all'),','.join(G),'*','9','50000000000','1'],'raw-first.txt','raw-first-stats.txt')
    assert all('limit'not in x for x in open('raw-first-stats.txt'))
    run([program('reduce'),'111','first-list.txt','raw-first.txt'],'first-counts.txt')
    files=[]
    for g in G:
        dest=g+'-independent.txt'
        run([program('single'),g,'9','0','*'],dest,g+'-progress.txt')
        files.append(dest)
    run([program('reduce'),'101','second-list.txt',*files],'second-counts.txt')
    for path in ('first-list.txt','second-list.txt'):
        assert sorted(open(path))==sorted(open('twofold.txt'))
    print('Both complete lists of 13,341 tilings agree.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    jobs={'lower':lower,'large':large,'twofold':twofold}
    for k in ['rebuild.py','describe.py']:
        subprocess.run([sys.executable,k],check=True)
    if not sys.argv[1:] or any(t in ('large','twofold')for t in sys.argv[1:]):
        subprocess.run([sys.executable,'types3.py'],check=True)
    for job in sys.argv[1:] or list(jobs):jobs[job]()
