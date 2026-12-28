"""Exact arithmetic verification of the determinant table. Run with python check.py."""
from csv import DictReader
from pathlib import Path
from math import isqrt
from parameters import orders
def verify():
    rows=list(DictReader(Path(__file__).with_name("bounds.csv").open()))
    assert [int(r['n']) for r in rows]==orders
    for row in rows:
        n,L,K,H,p,q,D,old=map(int,row.values())
        assert n%4==1 and isqrt(2*n-1)**2!=2*n-1
        assert 0<L<=8*n and (K+1)**2>2*n-1+L-1
        assert H%16==0 and H-16<L<=H
        # Enumerate both irregular row counts and irregular column counts.
        for a in range(1,(L-1)//8+1):
            for b in range(1,a+1):
                g=n-b
                r=g*(n-1)
                P=(b-1)*g+(K+b)**2
                assert (a*P<r) or ((L-1)*P < 8*a*r)
        assert q>0 and q<=p<n*q and n*(n-1)*(p**2-q**2)<=H*q**2
        num=(n*q+(n-1)*p)*(n*q-p)**(n-1)
        den=q**n
        step=1<<(n-1)
        assert D%step==0 and D<old
        assert D**2*den<=num<(D+step)**2*den
        print(f"n={n}: excess >= {H}, absolute determinant <= {D}")
    print(f"Verified {len(rows)} rows by integer arithmetic.")
if __name__=='__main__':verify()
