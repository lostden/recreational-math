"""Check all listed positions. Optional extra runs compare the enumerations."""
from analysis import *
from check import small,large,opposite
def main():
    if not __debug__:raise SystemExit('Use Python without -O.')
    allpairs=classes('positions.txt')
    assert len(allpairs)==24141
    both=set(allpairs)
    for a in (small,large):
        assert min(pairorbit(a,tuple(map(opposite,a))))in both
    # A two-column entry is accepted only after all 180 patterns have failed
    # separately against the indicated defense.
    boards={q for a in allpairs for q in a}
    for S,P,H in boards:
        assert max(S,P,H)<1<<49 and min(S,P,H)>=0
        assert not (S&P|H&S|H&P)
        assert S.bit_count()==4 and P.bit_count()<=10 and H.bit_count()<=4
        assert all((S|P)&x or (S|H)&y for x,y in TESTS)
    irr={v:tight(v)for v in boards}
    totals=Counter()
    for a,b in allpairs:
        assert not((a[0]|a[1])&(b[0]|b[1])or (a[0]|a[2])&(b[0]|b[2]))
        key=tuple(sorted((sum(inventory(a)),sum(inventory(b)))))
        orb=pairorbit(a,b)
        assert min(orb)==(a,b)
        totals[key,'classes']+=1
        totals[key,'oriented']+=2*len(orb)
        totals[key,'essential']+=irr[a] and irr[b]
        totals[key,'separate']+=not(a[1]&b[2]|a[2]&b[1])
    rows=[((16,18),21,5,21),((17,17),17,5,17),((17,18),1613,289,245),((18,18),22490,2482,802)]
    for k,c,f,e in rows:
        assert (totals[k,'classes'],totals[k,'separate'],totals[k,'essential'])==(c,f,e)
        print(k,c,f,e,totals[k,'oriented'])
    assert sum(totals[r[0],'oriented']for r in rows)==385528
    print('Checked all positions and all single deletions.')
    if len(sys.argv)==1:return
    if len(sys.argv)!=5:raise SystemExit('Expected first.txt second.txt pairs1.txt pairs2.txt')
    aa,bs=get(sys.argv[1])
    other=list(read(sys.argv[2]))
    assert len(other)==len(bs)==93760 and sorted(other)==bs
    assert Counter(map(inventory,other))=={(4,9,3):16,(4,10,2):80,(4,9,4):696,(4,10,3):3808,(4,10,4):89160}
    assert classes(sys.argv[3])==classes(sys.argv[4])==allpairs
    print('Both enumerations agree on every single board and pair.')
if __name__=='__main__':main()
