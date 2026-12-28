"""Minimum area rectangular polyVenn diagrams omitting the empty set.

Manas Agarwal with OpenAI Codex, December 2026. MIT license.
Usage: python rectangles.py minus 3 9     # 7 columns, 73 rows, 9 sets
       python rectangles.py plus 3 12     # 9 columns, 455 rows, 12 sets
       python rectangles.py minus 2 12    # 3 columns, 1365 rows, 12 sets

Integers are membership masks. Bit zero is the first set. Output is
row by row. The number of cells grows exponentially in the last argument.
"""
import sys
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUV"
COLUMNS = {
    3: ("04256731", "04673521", "75210463", "27310465"),
    4: ("804C67EFAB9D5132", "FBE8A19D574C6230", "4573B981062AECFD"),
    5: ("408CEAQBRPTOSKLNJHGI2391D75FVUM6",
        "VTS4FKLHI075D13M6N2J9BCUEARQP8OG",
        "I3JNRL54M672EBA8CFDTSVUQKOG0H1P9")
}
CAP = [[1,2,12], [3,6,14], [5,4,10], [9,13,11], [8,15,7]]

def tile(q):
    return [list(map(ALPHABET.index,row)) for row in zip(*COLUMNS[q])]

def seed(p):
    """Bultena, Klimesh and Ruskey, JoCG 3 (2012), Fig. 5 and Theorem 7.
    Return 2**p - 1 rows with 2**p + 1 entries per row.
    """
    a = [[0,1],[2,3]]
    for t in range(1,p):
        m = 1 << t
        def expand(x,y):
            if x < m and y < m:
                s,b = x%2, y%2
            elif x >= m and y < m:
                s,b = y%2, 1-x%2
            elif x < m and y >= m:
                s,b = 1-y%2, x%2
            else:
                s,b = 1-x%2, 1-y%2
            return 4*a[y//2][x//2]+s+2*b
        a = [[expand(x,y) for x in range(2*m)] for y in range(2*m)]
    return [row+[a[0][j]] for j,row in enumerate(a[1:],1)]

def inflate(old,block,q):
    """Replace each old row by a copy of the block, reversing alternate copies."""
    return [[(x<<q) | y for x,y in zip(row,tag)]
            for i,row in enumerate(old)
            for tag in (block if i%2 == 0 else reversed(block))]

def parts(q):
    # Four and six suffice in the even case. Use two threes for a six.
    if q < 3:
        raise ValueError("Need at least three bits")
    if q <= 5:
        return [q]
    if q%2 == 0:
        return [4]*(q//4) if q%4 == 0 else [4]*((q-6)//4)+[3,3]
    return [3]+parts(q-3)

def remap(value,indices):
    return sum(((value>>i)&1)<<k for i,k in enumerate(indices))

def make_block(q,left,mid,right,plus):
    """Return a q-bit block with three constant regions in its top row."""
    a = [[0]*(left+mid+right)]
    for t in parts(q):
        assert min(left,mid,right)>0 and (t != 3 or left >= 2)
        def widen(row):
            front = [row[0]] + [row[1]]*(left-1) if t == 3 else [row[0]]*left
            return front + [row[-2]]*mid + [row[-1]]*right
        a = inflate(a,[widen(row) for row in tile(t)],t)
    x,y = a[0][0],a[0][-1]
    assert not x&y and y and a[0] == [x]*left+[(1<<q)-1]*mid+[y]*right
    X = [j for j in range(q) if x>>j&1]
    Y = [j for j in range(q) if y>>j&1]
    Z = [j for j in range(q) if not ((x|y)>>j & 1)]
    if plus:
        # Left extras use even positions, right extras use odd ones.
        pairs = list(zip(X,range(0,q,2))) + list(zip(Y,range(1,q,2)))
        assert len(pairs)==len(X)+len(Y)
    else:
        # The 1 and 2 bits are missing at left. The 2 bit is present at right.
        pairs = [(Z[0],0),(Y[0],1)]
    dest = dict(pairs)
    unused = iter(sorted(set(range(q))-set(dest.values())))
    perm = [dest[k] if k in dest else next(unused) for k in range(q)]
    return [[remap(c,perm) for c in row] for row in a]

def rectangle(family,p,n):
    """Compute the rectangular array for either of the two families."""
    if p<2 or family not in ("minus","plus"):
        raise ValueError("Choose minus or plus and p >= 2")
    if family == "minus" and p == 2:
        if n<2 or n%2:
            raise ValueError("The three-column case requires positive even n")
        a = [[1,3,2]] if n%4 else CAP
        for _ in range((n-2)//4):
            a = CAP + inflate(a,tile(4),4)
        return a
    plus = family=="plus"
    q = 2*p if plus else p
    if n < 2*p or n%q:
        raise ValueError("Require n >= 2p and divisibility by 2p (plus) or p (minus)")
    start = seed(p)
    a = start if plus else list(map(list,zip(*start)))
    if n == 2*p:
        return a
    if plus:
        h = 1 << (p-1)
        block = make_block(q,h-1,2,h,True)
        cap = start
    else:
        w = (1<<p)-1
        block = make_block(q,2,w-3,1,False)
        cap = [[1,3,7]+[i for i in range(1,w+1) if i not in (1,2,3,7)]+[2]]
    for _ in range((n-2*p)//q):
        a = cap + inflate(a,block,q)
    return a

if __name__ == "__main__":
    for row in rectangle(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])):
        print(*row)
