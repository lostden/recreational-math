"""Verify the solids from the coordinate file, using only Python 3.
Put the CSV in the same directory as this file. Run with ordinary Python 3.
Submitted by Manas Agarwal with computational work by OpenAI Codex.
"""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import permutations,product
import csv

def unit(v):
    return sum(map(abs,v))==1

def spins(shape):
    for axes in permutations([0,1,2]):
        inv=sum(axes[i]>axes[j] for i in range(3) for j in range(i+1,3))
        for a,b,c in product([-1,1],repeat=3):
            if a*b*c*(-1)**inv<0:continue
            yield {(a*p[axes[0]],b*p[axes[1]],c*p[axes[2]]) for p in shape}

def normalized(S):
    a,b,c=map(min,zip(*S))
    return frozenset((x-a,y-b,z-c) for x,y,z in S)

def check(rows):
    shapes={'Q':{(x,y,0) for x,y in product([0,1],repeat=2)},
            'X':{(x,y,0) for x,y in product([-1,0,1],repeat=2) if x*y==0},
            'G':{(0,0,0),(1,0,0),(1,1,0),(1,1,1),(2,1,1)}}
    good={k:{normalized(R) for R in spins(V)} for k,V in shapes.items()}
    blocks=defaultdict(list)
    for key,i,t,x,y,z in rows:blocks[key,int(i),t].append((int(x),int(y),int(z)))
    for label,n,m,empty in [('QX',69,333,14),('GX',91,455,12),('QX-2',409,1797,0)]:
        occupied=set()
        used={}
        for (key,i,t),P in blocks.items():
            if key!=label:continue
            assert i not in used and t in label[:2]
            assert len(set(P))==len(P) and normalized(P) in good[t]
            assert not occupied.intersection(P)
            used[i]=t
            occupied.update(P)
        assert sorted(used)==list(range(1,n+1))
        assert set(used.values())==set(label[:2]) and len(occupied)==m
        assert n%2==m%2==1
        queue=[(0,0,0)]
        visited=set(queue)
        for p in queue:
            for q in occupied-visited:
                if unit(tuple(x-y for x,y in zip(p,q))):
                    visited.add(q)
                    queue.append(q)
        assert visited==occupied
        for i,j,k in permutations([0,1,2]):
            for a,b,c in product([-1,1],repeat=3):
                assert {(a*p[i],b*p[j],c*p[k]) for p in occupied}==occupied
        r=1+max(abs(x) for p in occupied for x in p)
        left=set(product(range(-r,r+1),repeat=3))-occupied
        todo=[(r,r,r)]
        left.remove(todo[0])
        for p in todo:
            for j,s in product(range(3),[-1,1]):
                q=p[:j]+(p[j]+s,)+p[j+1:]
                if q in left:
                    left.remove(q)
                    todo.append(q)
        assert len(left)==empty
        print(label,dict(Counter(used.values())),m,'cells, connected, all 48 symmetries,',
              empty,'enclosed empty cells')
    assert set(key for key,i,t in blocks)=={'QX','GX','QX-2'}

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use ordinary Python with assertions enabled')
    path=Path(__file__).with_name('cube-coordinates.csv')
    with path.open(newline='') as f:
        data=csv.reader(f)
        assert next(data)==['pair','tile','piece','x','y','z']
        check(data)

# Planar tilings. The origin is at top left.

def read(s):
    return frozenset((x,y) for y,row in enumerate(s.split('/'))
                     for x,c in enumerate(row) if c=='#')

def shift(T,i,j):
    return frozenset((x+i,y+j) for x,y in T)

def orientations(s):
    P=read(s)
    result=set()
    for turn in range(4):
        P={(-y,x) for x,y in P}
        for sign in [1,-1]:
            T={(x,sign*y) for x,y in P}
            i,j=map(min,zip(*T))
            result.add(shift(T,-i,-j))
    return result

def halo(T):
    return set().union(*(shift(T,i,j) for i,j in product([-1,0,1],repeat=2)))

def pieces(A,B):
    for s in [A]+B:
        for T in orientations(s):
            yield s!=A,T

def patch(A,B,k,regions):
    """Cover each finite patch. Keep every cell of every tile, even beyond it.
    """
    counts=[0,0]
    placements={}
    def choices(p):
        if p in placements:return placements[p]
        options=[]
        for isolated,T in pieces(A,B):
            for x,y in T:
                if p[0]<x or p[1]<y:continue
                P=shift(T,p[0]-x,p[1]-y)
                xmax,ymax=map(max,zip(*P))
                options.append((P,halo(P) if isolated else set(),xmax,ymax))
        placements[p]=options
        return options
    area_unit=3 if len(B)==2 else 5
    for w,h,a,b in regions:
        required={(x,y) for x,y in product(range(w),range(h)) if x<a or y<b}
        entire=w!=k and h!=k
        if entire and len(required)%area_unit:continue
        counts[0]+=1
        def cover(U,F,R,types):
            counts[1]+=1
            if not U:return not entire or types==3
            p=min(U,key=lambda pt:(sum(pt),pt[1]))
            for P,Z,x,y in choices(p):
                if w!=k and x>=w or h!=k and y>=h:continue
                if a!=k and b!=k and x>=a and y>=b:
                    if any(i>=a and j>=b for i,j in P):continue
                if F&P or Z and R&P:continue
                if cover(U-P,F|P,R|Z,types|(2 if Z else 1)):return True
            return False
        assert not cover(required,set(),set(),0),(A,B,k,w,h,a,b)
    return counts

def shapes(k,low,kind,edge=None):
    for w in range(low,k+1):
        for h in range(w,k+1):
            if kind=='rectangle':
                yield w,h,w,h
                continue
            for a in range(1,w+(w==k)):
                for b in range(1,h+(h==k)):
                    if w==h and a>b:continue
                    if edge and (w>=edge and b>=edge or h>=edge and a>=edge):
                        continue
                    yield w,h,a,b

def band(A,B,k,any_width=False):
    """Test for a complete top band. Retain any cells overshooting the bottom."""
    s=k+4
    def bits(T):
        return sum(1<<(s*x+y) for x,y in T if x>=0 and 0<=y<s)
    choices=[[] for y in range(k)]
    later=[]
    for isolated,T in pieces(A,[B]):
        for j in range(k):
            P=shift(T,0,j)
            item=bits(P),bits(halo(P)) if isolated else 0
            start=[y for x,y in P if x==0 and y<k]
            for y in start:choices[y].append(item)
            if not start:later.append(item)
    target=1 if any_width else k
    states=[(0,0,0)]
    seen=set(states)
    def finish(F,R,j):
        # A tile can start below the band and enter it in a later column.
        # Include every compatible subset of those optional starts.
        assert (F>>s) or width<target
        state=F>>s,(R&~F)>>s,width
        if state not in seen:
            seen.add(state)
            states.append(state)
        for i in range(j,len(later)):
            m,z=later[i]
            if not (m&F or z and m&R):
                finish(F|m,R|z,i+1)
    def fill(F,R):
        holes=(~F)&((1<<k)-1)
        if not holes:
            finish(F,R,0)
            return
        for m,z in choices[holes.bit_length()-1]:
            if not (m&F or z and m&R):fill(F|m,R|z)
    for F,R,d in states:
        width=min(target,d+1)
        fill(F,R)
    return len(seen)

hexes=['#.#/###/.#','.#/##/.##/.#','.#/###/.#/.#']
small=['###','##/#']
pents=dict(zip('FILNPTUVWXYZ',
 ['.##/##/.#','#####','#/#/#/##','#/#/##/.#','##/##/#','###/.#/.#',
  '#.#/###','#/#/###','#/##/.##','.#/###/.#','#/##/#/#','##/.#/.##']))
corner_only={4:'TU TW XP XY',6:'TN UI UV VF VU XL XU',8:'UN'}
with_band={'TI':(7,12),'WI':(3,4),'WV':(3,4),'ZI':(3,4),'ZL':(3,8),'ZY':(3,4)}

def tests():
    for i,A in enumerate(hexes):
        for kind,k in [('rectangle',7 if i==0 else 3),('L',8 if i==0 else 3)]:
            result=patch(A,small,k,shapes(k,3,kind))
            print('ABC'[i],kind,k,result)
    for k,string in corner_only.items():
        for a,b in string.split():
            print(a+b,k,patch(pents[a],[pents[b]],k,shapes(k,2,'L')))
    for (a,b),(r,k) in with_band.items():
        A,B=pents[a],pents[b]
        n=band(A,B,r)
        print(a+b,r,k,n,patch(A,[B],k,shapes(k,2,'L',r)))
    # For U with isolated T, no top 11 rows are possible, even at width 1.
    # Both arm thicknesses must be at most 10. A tip extending 8 columns
    # past the bend needs its first 6 columns covered within its own width,
    # since a U or T spans at most 3 columns. Test every thickness up to 10.
    A,B=pents['U'],pents['T']
    print('UT band',band(A,B,11,True))
    for h in range(1,11):
        assert not tip(A,B,h)
    small_L=((w,h,a,b) for w in range(2,18) for h in range(w,18)
        for a in range(max(1,w-7),min(w,11))
        for b in range(max(1,h-7),min(h,11)) if w<h or a<=b)
    print('UT remaining boards',patch(A,[B],18,small_L))

def tip(A,B,h):
    target=set(product(range(6),range(h)))
    options={p:[] for p in target}
    for isolated,T in pieces(A,[B]):
        for x,y in target:
            P=shift(T,x,y)
            if any(v>=h for u,v in P):continue
            for p in P&target:options[p].append((P,halo(P) if isolated else set()))
    def probe(U,F,R):
        if not U:return True
        for P,Z in options[min(U)]:
            if F&P or Z and R&P:continue
            if probe(U-P,F|P,R|Z):return True
        return False
    return probe(target,set(),set())

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions and run again.')
    tests()
    print('Verified 6 hexomino cases and 19 ordered pentomino pairs.')
