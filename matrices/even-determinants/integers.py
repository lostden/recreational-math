"""Check the exceptional orders and determinant rounding with integers."""
from csv import DictReader
from pathlib import Path
from math import isqrt


def two_squares(m):
    return any(isqrt(m - k*k)**2 == m - k*k for k in range(isqrt(m)+1))


def check():
    with Path(__file__).with_name('even-bounds.csv').open() as f:
        table = [tuple(map(int, row.values())) for row in DictReader(f)]
    orders = [n for n in range(34,107,4) if not two_squares(2*n-2)]
    assert orders == [row[0] for row in table] == [34,58,70,78,94,106]
    for n,a,d,ew in table:
        assert a == 2*n-2
        assert ew == a*(n-2)**(n//2-1)
        sq = 4*n*(n-2)**(n-1)
        unit = 1 << (n-1)
        assert ew**2 - sq == 4*(n-2)**(n-2)
        assert d % unit == 0 and 0 < d < ew
        assert d*d <= sq < (d+unit)**2
        print(n, d)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please run checks without -O.')
    check()
