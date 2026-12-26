"""Construct and check sparse digit grids for Erich Friedman's Math Magic, June 2011.
https://erich-friedman.github.io/mathmagic/0611.html
All minimizations count occupied cells. Equal-size tie breaks are not claimed.
"""
from collections import Counter
from itertools import count


def is_power(word, base):
    if not word or word.startswith('0'):
        return False
    value = int(word)
    while value % base == 0:
        value //= base
    return value == 1


def verify(grid, br, bc):
    assert len(set(map(len, grid))) == 1
    rows = [s.replace('.', '') for s in grid]
    cols = [''.join(c).replace('.', '') for c in zip(*grid)]
    assert all(is_power(w, br) for w in rows)
    assert all(is_power(w, bc) for w in cols)
    return sum(map(len, rows))


def lower_bound(target, base):
    # The first power containing a digit is also a shortest such power.
    lengths = {}
    for exponent in count():
        word = str(base**exponent)
        for digit in word:
            lengths.setdefault(digit, len(word))
        if set(target) <= lengths.keys():
            return sum(lengths[d] for d in target)


def binary_grid(n):
    target = str(2**n)
    above, below = [], []
    columns = dict(zip('012345689','1024 1 2 32 4 512 16 8 8192'.split()))
    def add(side, entries):
        side.append(''.join(entries.get(i,'.') for i in range(len(target))))
    # Cover each 7 by pairing it with a different 0 to its right.
    # In those columns place 32768 and 2048 respectively.
    paired = set()
    for i, d in enumerate(target):
        if d == '7':
            j = next(j for j in range(i+1,len(target)) if target[j]=='0' and j not in paired)
            paired.update((i,j))
            add(above,{i:'3',j:'2'})
            add(above,{i:'2'})
            add(below,{i:'6',j:'4'})
            add(below,{i:'8'})
            add(below,{j:'8'})
    for i, d in enumerate(target):
        if i not in paired:
            before, _, after = columns[d].partition(d)
            for digit in before:
                add(above,{i:digit})
            for digit in after:
                add(below,{i:digit})
    return above+[target]+below


# Row values transcribed from the symmetric examples on Friedman's page.
source_rows = {
 12:[4,1024,4096,64,2,4],
 14:[1,16,16384,8,4],
 16:[16,65536,512,32,64],
 18:[2,262144,2,1,4,4],
 19:[524288,2,4,2,8,8],
 22:[1,4,1,4194304,4,32,1024,4],
 23:[8,32,8,8,16,8388608,8,2],
 25:[32,33554432,512,256,4,4,32,2],
 26:[1,16,67108864,1,1024,8,8,64,4],
 28:[2,16,8,4,32,268435456,4,256,64],
 29:[8,512,32,64,8,536870912,4096,8192,16,2,2,2],
 33:[8,128,512,2048,4096,8589934592,32,64,512,8192,2,2],
}


def print_result(base, n, grid, source, expected=None):
    target = str(base**n)
    assert target in [s.replace('.','') for s in grid]
    size = verify(grid, base, base)
    if expected is None:
        assert size == lower_bound(target,base)
    else:
        assert size == expected
    assert all(is_power(str(x),base) for x in source)
    previous = sum(len(str(x)) for x in source)
    assert previous > size
    print(f'{base}^{n} = {target}   symmetric example {previous}   unrestricted optimum {size}')
    print(*grid,sep='\n',end='\n\n')


def words(base,budget):
    for n in count():
        p = str(base**n)
        if len(p)>budget:
            return
        yield p


def multisets(base,budget):
    # Enumerate all multisets of powers subject to the digit budget.
    # Each key sorts all digits across the multiset into one string.
    out=Counter()
    choices=list(words(base,budget))
    def visit(first, concat):
        if concat:
            out[''.join(sorted(concat))]+=1
        for j in range(first,len(choices)):
            if len(concat)+len(choices[j])>budget:
                break
            visit(j,concat+choices[j])
    visit(0,'')
    return out


def prove_2187():
    # A row of four digits 2187 forces column lengths >=2,1,2,2.
    # The 7-column is 27 or 729 at budget 8. In either case its 2 needs
    # a digit to its right, since powers of 3 never end in 2. That uses
    # the last free cell, so all four columns are shortest (27,1,81,27).
    # The 2 above the last 7 is thus alone except for the extra digit
    # to its right. The only two-digit power starting with 2 is 27, but
    # the fifth column would then spell 7 by itself, impossible.
    assert list(words(3,3))==['1','3','9','27','81','243','729']
    assert {pow(3,i,10) for i in range(4)}=={1,3,7,9}
    print_result(3,7,['2187.','..1..','7..29','...9.'],[2187,1,81,729,9],9)


def prove_mixed():
    # Any grid must have equal digit counts in the row and column lists.
    # At budget 7, only the displayed multiset works beyond isolated 1s.
    a,b=multisets(3,7),multisets(7,7)
    assert {k for k in a.keys() & b.keys() if set(k)!={'1'}} == {'1147779'}
    assert a['1147779']==b['1147779']==1
    grid=['177147','....9.']
    assert verify(grid,3,7)==7
    print('Rows base 3, columns base 7. Minimum of 7 cells beyond isolated 1s.')
    print(*grid, sep='\n',end='\n\n')


if __name__=='__main__':
    prove_mixed()
    prove_2187()
    print_result(5,6,['15625','..25.','..5..'],[1,5,15625,25,5])
    for n, source in source_rows.items():
        print_result(2,n,binary_grid(n),source)
