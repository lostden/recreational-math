from types3 import *
with open('matrices.txt','w')as f:
    for g in groups:
        G=group(g)
        print(g,len(G),file=f)
        for m in G:print(*(s*(i+1)for s,i in m),file=f)
