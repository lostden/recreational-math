"""Explicit tilings for the three-square question in Friedman's May 2020 Math Magic.

Run with Python 3, for example python triples.py 2 --csv example.csv
Each CSV row gives a connected group of three squares. Each square is
specified by its lower-left corner in the rectangle and its side length.
"""
import argparse
import csv
from itertools import accumulate


def column_plan(m):
    if m < 1:
        raise ValueError('m must be positive')
    letters = ''
    starts = []

    def append(block, counts):
        nonlocal letters
        assert len(block) == len(counts) + 2
        if letters:
            assert letters[-1] == block[0]
            starts.append(0)
            letters += block[1:]
        else:
            letters = block
        starts.extend(counts)

    for j in range(m):
        d, e = m-j, j+1
        append('CBA'*d+'CB', [x for h in range(d) for x in
                              (2*(d-h), 2*j+1+h, h+1)])
        append('BCA'*d, [x for h in range(d) for x in
                         (m+j+1-h, d-1-h, 2*h+2)][:-2])
        append('ACB'*e, [x for h in range(e) for x in
                         (2*d+h, 2*(j-h), h+1)][:-2])
        append('BCA'*e+'BC', [x for h in range(e) for x in
                              (e-h, 2*m-j-1-h, 2*h+2)])
    starts += [0, 0]
    sides = dict(A=m*(2*m+1), B=2*m*(m+1), C=(m+1)*(2*m+1))
    H = 2*m*(m+1)*(2*m+1)
    assert all(letters.count(k) == v for k, v in sides.items())
    assert len(starts) == len(letters) and sum(starts) == H
    for i, count in enumerate(starts):
        assert count >= 0
        assert not count or set(letters[i:i+3]) == set('ABC')
        assert sum(starts[max(0,i-2):i+1]) * sides[letters[i]] == H
    return H, [sides[k] for k in letters], starts


def tile(m):
    H, widths, starts = column_plan(m)
    sums = [0] + list(accumulate(starts))
    groups = [[] for _ in range(H)]
    for top in (False, True):
        # Alternating global group numbers put half the starts into each lane.
        active = {}
        for i, width in enumerate(widths):
            first = sums[max(0, i-2)]
            size = (sums[i+1]+int(top))//2 - (first+int(top))//2
            assert size in (m,m+1)
            active = {j:t for j,t in active.items() if t >= first}
            assert len(active) <= size
            if size in active:
                # A lane loses one row. Compress past one unoccupied position.
                gap = next(j for j in range(size) if j not in active)
                active = {j-(j>gap):t for j,t in active.items()}
            free = iter(j for j in range(size) if j not in active)
            for t in range(sums[i],sums[i+1]):
                if t % 2 == (0 if top else 1):
                    active[next(free)] = t
            assert len(active) == size
            for j,t in active.items():
                row = H//width-1-j if top else j
                groups[t].append((i, row))
    return verify(H, widths, groups)


def verify(H, widths, groups):
    lefts = [0] + list(accumulate(widths))
    W = lefts[-1]
    assert W == sum(s*s for s in set(widths))
    used, result = set(), []
    for group in groups:
        assert len(group) == 3
        squares = []
        for i,j in group:
            assert 0 <= i < len(widths) and 0 <= j < H//widths[i]
            assert (i,j) not in used
            used.add((i,j))
            squares.append((lefts[i], j*widths[i], widths[i]))
        assert len({s for x,y,s in squares}) == 3
        for (x,y,s),(u,v,t) in zip(squares, squares[1:]):
            assert x+s == u and max(y,v) < min(y+s,v+t)
        result.append(squares)
    assert len(used) == sum(H//w for w in widths)
    return W,H,result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('m', type=int)
    parser.add_argument('--csv')
    args = parser.parse_args()
    W,H,result = tile(args.m)
    print(f'Verified {W} by {H}, sides {sorted(s for x,y,s in result[0])}, {len(result)} groups.')
    if args.csv:
        with open(args.csv, 'w', newline='') as file:
            out = csv.writer(file)
            out.writerow(['group','x1','y1','s1','x2','y2','s2','x3','y3','s3'])
            for n, group in enumerate(result, 1):
                out.writerow([n] + [v for square in group for v in square])
