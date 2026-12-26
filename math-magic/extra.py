"""Further cases in which the sum of shortest column lengths is unattainable."""
from verify_grids import words, lower_bound, print_result
from itertools import product


def impossible_at_lower(n):
    # At the basic lower bound every occupied column crosses the target,
    # and each is a shortest power of two containing its crossing digit.
    # Every 7 column is 32768, so in a row above the target its 3 must
    # occur. No compatible row word can be built in the two cases below.
    target = str(2**n)
    j=target.index('7')
    def options(digit):
        m=lower_bound(digit,2)
        return {a for w in words(2,m) for i,c in enumerate(w) if c==digit for a in '.'+w[:i]}
    choices=[options(d) for d in target]
    assert choices[j]==set('.32')
    choices[j]={'3'}
    possible=set(words(2,len(target)))
    assert not any(''.join(t).replace('.','') in possible for t in product(*choices))

cases={
 31:([2,1,4,2147483648,4,8,32,64,4,8],
     ['...3......2','...2.......','2147483648.','......2....','...6...4...','...8.......']),
 32:([4,128,1,8192,4,8192,16,4294967296,2,8192,64,2,2],
     ['.....1.....','..8........','..1........','....8......','....1......','........8..','........1..','......3...2','......2....','4294967296.','..2........','....2......','........2..','......6..4.','......8....']),
}
if __name__=='__main__':
    for n,(old,grid) in cases.items():
        impossible_at_lower(n)
        print_result(2,n,grid,old,lower_bound(str(2**n),2)+1)
