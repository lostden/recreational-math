"""Suffix test for June 2011, decimal powers of seven."""
def ok(k,d):
    return set(str(pow(7,k,10**d))) <= set('01379')
p, E = 1,[0]
for d in range(1,14):
    q=4 if d<=2 else p*(5 if d<=5 else 10)
    assert pow(7,q,10**d)==1
    E=[k for e in E for k in range(e,q,p) if ok(k,d)]
    p=q
result=(p,len(E),sorted(k for k in E if ok(k,60)))
assert result==(50_000_000_000,781_250,[0,1])
assert 7**25>10**21
print(result)
