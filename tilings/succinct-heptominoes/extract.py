"""Restore the extra price hints with Python's standard library."""
from pathlib import Path
import lzma
import shutil

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    with lzma.open(root/'prices.txt.xz') as a,(root/'prices.txt').open('wb')as b:
        shutil.copyfileobj(a,b)
    print('Restored prices.txt')
