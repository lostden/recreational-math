"""List all automorphisms of the icosahedron as edge permutations."""
from graphs import *
def actions():
    es=icosahedron()
    def rec(order):
        if len(order)==12:
            yield [es.index(edge(order[i],order[j])) for i,j in es]
            return
        for j in range(12):
            if j in order:continue
            if all(((i,len(order))in es)==(edge(v,j)in es)for i,v in enumerate(order)):
                yield from rec(order+[j])
    return list(rec([]))
if __name__=='__main__':
    a=actions()
    assert len(a)==120 and len(set(map(tuple,a)))==120
    with open('actions.dat','w',newline='\n')as f:
        for row in a:print(*row,file=f)
