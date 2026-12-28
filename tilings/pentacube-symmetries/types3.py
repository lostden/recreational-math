"""Inputs for 31 even symmetry classes of polycubes.
The group codes are those used on George Sicherman's Polycube Oddities pages.
"""
from shapes import *
from functools import lru_cache
import sys
B=111
def code(q):return q[0]+B*q[1]+B*B*q[2]
def undo(v):
    x=(v+B//2)%B-B//2
    v=(v-x)//B
    y=(v+B//2)%B-B//2
    return x,y,(v-y)//B
sigs=dict(e=(1,2,3),x=(-1,2,3),y=(1,-2,3),z=(1,2,-3),h=(-1,-2,3),g=(1,-2,-3),
          d=(2,1,3),c=(-2,1,3),t=(2,3,1),p=(-2,-1,-3),f=(2,1,-3),u=(-2,1,-3),i=(-1,-2,-3))
groups=dict(E4='z',F5='d',B6='h',C4='f',K6='i',
            CE3='zd',BE4='hz',A12='c',EE4='xy',BF6='hd',CK6='di',BB10='hg',J10='u',BC10='hf',
            FF4='td',H12='ti',CD10='tp',
            EF6='cd',EFF7='hdz',EEE6='xyz',CJ6='xyu',AB16='cg',AE8='cz',BFF8='hdg',
            CF6='tdi',BD34='ht',BBC2='cdz',DEE25='hti',R56='ct',CCC20='htd',G1='cti')
def matrix(a):return tuple(((-1 if i<0 else 1),abs(i)-1)for i in a)
def mul(a,b):return tuple((s*b[i][0],b[i][1])for s,i in a)
def group(name):
    g=[matrix(sigs['e'])]
    for a in g:
        for c in groups[name]:
            b=mul(a,matrix(sigs[c]))
            if b not in g:g.append(b)
    return tuple(g)
def equal_type(G,H):
    if len(G)!=len(H):return False
    return any({mul(x,y)for x in G}=={mul(y,x)for x in H}for y in allops)
@lru_cache(None)
def normalizer(name,rot):
    G=group(name)
    return tuple(y for y in (rotations if rot else allops)if {mul(x,y)for x in G}=={mul(y,x)for x in G})
def chosen(k,p,G,name,cap):
    first,many=placements(p,G)
    A=normalizer(name,G==rotations)
    S=group(name)
    special=name in ('FF4','CD10')
    # A 3-fold axis may miss every occupied cell. The mirror or
    # the half-turn still fixes at least one occupied cube.
    m=[0]if not special else range(-(5*cap-1)//(2 if name=='FF4' else 4),1+(5*cap-1)//(2 if name=='FF4'else 4))
    reduced={}
    for j in m:
        r=(-(j//2),-(j//2),j-j//2)if name=='FF4' else (j,-j,0)
        for b in many:
            t=tuple((q[0]+r[0],q[1]+r[1],q[2]+r[2]) for q in b)
            if special:
                # Use the translated anchor above without further reduction.
                rep=tuple(sorted(code(q)for q in t))
            else:
                centres=[q for q in t if all(op(q,h)==q for h in S)]
                rep=min(tuple(sorted(code(op(shift(q,c),h))for q in t)) for c in centres for h in A)
            reduced[rep]=min(abs(j),reduced.get(rep,100))
    return sorted((v,*k)for k,v in reduced.items()),sorted(tuple(sorted(map(code,t)))for t in many)
def write(names,cap):
    old=[]
    with open('groups.txt','w')as f:
        for name in names:
            G=group(name)
            assert all(not equal_type(G,H) for H in old)
            old.append(G)
            print(name,len(G),flush=True)
            print(name,len(G),file=f)
            for g in G:
                print(*(s*(i+1)for s,i in g),file=f)
            for k,p,allowed in catalogue():
                R,T=chosen(k,p,allowed,name,cap)
                print(k,len(R),len(T),file=f)
                for t in R+T:print(*t,file=f)
            print('END',file=f)
if __name__=='__main__':
    write(sys.argv[1:] or list(groups),9)
