"""Count tilings at the next odd size for the eleven cases lacking pure inversion.
Start from either of the two exhaustive programs. One program defers the
two-piece extension to the last step, the other includes it in the recursion.
"""
from pathlib import Path
import subprocess,sys
from time import monotonic
def run(second=False):
    opt='second' if second else 'odd'
    exe=Path(opt+('.exe' if sys.platform=='win32' else '')).resolve()
    for n,keys in [(3,'I X Z'),(5,'P12 P20 P20m'),(7,'P22m'),(9,'T U P09 P09m')]:
        t=monotonic()
        print('Run',opt,n,keys,flush=True)
        fname=opt+'-'+str(n)+'.txt'
        with open(fname,'w')as f:subprocess.run([str(exe),str(n),'+',*keys.split()],stdout=f,check=True)
        print('Finished',n,'in',round(monotonic()-t,1),'seconds',flush=True)
if __name__=='__main__':run('second'in sys.argv[1:])
