"""Independent local tests and unit-cell boundary checks. Run python check.py."""
from rectangles import COLUMNS, CAP, rectangle, tile, parts

def row_test(a,n):
    # All n bits occupy overlapping, nonempty row intervals.
    w=len(a[0])
    for k in range(n):
        prev=range(w)
        for row in a:
            assert len(row)==w
            xs=[j for j,v in enumerate(row) if v>>k&1]
            assert xs and xs[-1]-xs[0]+1==len(xs)
            assert max(prev[0],xs[0])<=min(prev[-1],xs[-1])
            prev=xs

def check_tiles():
    for t in COLUMNS:
        block=tile(t)
        assert all(sorted(col)==list(range(1<<t)) for col in zip(*block))
        row_test(block,t)
        mid=block[0][-2]
        x,y=block[0][0],block[0][-1]
        assert mid==(1<<t)-1 and y>0 and not x&y and (x|y)!=mid
        assert all(u==x for u in block[0][:-2])
        assert 2*max(x.bit_count(),y.bit_count())<=t
    assert sorted(v for row in CAP for v in row)==list(range(1,16))
    row_test(CAP+tile(4),4)
    for t in range(3,200):
        assert sum(parts(t))==t
    print("Local tests passed for all three blocks and the width-three cap.",flush=True)

def check(a,n,verbose=True):
    h,w=len(a),len(a[0])
    assert h*w==2**n-1 and all(len(row)==w for row in a)
    cells=[v for row in a for v in row]
    assert sorted(cells)==list(range(1,1<<n))
    for bit in range(n):
        # Trace the oriented exposed edges. There must be just one
        # directed cycle, without repeated vertices, for every polyomino.
        b=1<<bit
        succ={}
        def put(x,y):
            assert x not in succ, ("two outgoing edges",n,w,bit,x)
            succ[x]=y
        for i,x in enumerate(cells):
            if not x&b:continue
            r,c=divmod(i,w)
            u=i+r
            if r==0 or not cells[i-w]&b:put(u,u+1)
            if c+1==w or not cells[i+1]&b:put(u+1,u+w+2)
            if r+1==h or not cells[i+w]&b:put(u+w+2,u+w+1)
            if c==0 or not cells[i-1]&b:put(u+w+1,u)
        root=next(iter(succ))
        u=succ.pop(root)
        while u!=root:u=succ.pop(u)
        assert not succ, ("extra boundary component",n,w,bit,len(succ))
    if verbose:print(f"{n:2d} sets, {w} by {h}, {h*w} labels, {n} simple cycles",flush=True)

if __name__ == "__main__":
    check_tiles()
    for n in range(2,19):
        for p in range(2,n//2+1):
            if n%p==0:check(rectangle("minus",p,n),n)
            if n%(2*p)==0:check(rectangle("plus",p,n),n)
    check(rectangle("minus",2,2),2)
    check(rectangle("minus",5,20),20)
    check(rectangle("plus",5,20),20)
    check(rectangle("plus",3,18),18)
    print("All boundary checks passed.")
