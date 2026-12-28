"""Mike Keith's weight conjectures. Manas Agarwal with OpenAI Codex.
Save with a .py extension. Run with Python 3.10+ and python-flint 0.9.0
in an empty folder. The output is a 900-row file named weight-counts.csv.
No network is needed. The few hints below come from the arithmetic in
Patrick De Geest's table at https://www.worldofnumbers.com/repunits.htm
Every factor and product is checked. No completeness assumption is needed.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import prod,isqrt
from bisect import bisect_right
import csv
from flint import fmpz

# For length t, divide out known primes to their full multiplicity.
# A hint is included only if the remaining cofactor needs splitting.
hints = {
    3: [3],
    5: [41],
    6: [7],
    7: [239],
    8: [73],
    11: [21649],
    13: [53, 79],
    15: [31],
    16: [17],
    17: [2071723],
    18: [19],
    20: [3541],
    21: [43, 1933],
    22: [23, 4093],
    25: [21401, 25601],
    26: [859],
    27: [757],
    28: [29, 281],
    29: [3191, 16763, 43037, 62003],
    30: [211, 241],
    31: [2791, 6943319],
    32: [353, 449, 641, 1409],
    33: [67],
    34: [103, 4013],
    35: [71, 123551],
    37: [2028119, 247629013],
    40: [1676321],
    41: [83, 1231, 538987],
    42: [127, 2689],
    43: [173, 1527791, 1963506722254397],
    44: [89, 1052788969],
    45: [238681],
    46: [47, 139, 2531],
    47: [35121409],
    49: [505885997],
    50: [251, 5051],
    51: [613, 210631, 52986961],
    52: [521],
    53: [107, 1659431, 1325815267337711173],
    54: [70541929],
    55: [1321, 62921, 83251631],
    56: [7841],
    57: [21319, 10749631],
    58: [59],
    59: [2559647034361],
    60: [61, 4188901],
    61: [733, 4637, 329401, 974293, 1360682471, 106007173861643],
    63: [10837, 23311, 45613, 45121231],
    64: [19841, 976193, 6187457],
    65: [162503518711],
    66: [599144041],
    67: [493121, 79863595778924342083],
    68: [28559389, 1491383821],
    69: [277, 203864078068831],
    70: [4147571],
    71: [241573142393627673576957439049],
    72: [3169, 98641],
    73: [12171337159, 1855193842151350117],
    74: [7253, 422650073734453],
    75: [151, 4201],
    76: [722817036322379041],
    77: [5237, 42043, 29920507],
    78: [157, 6397, 216451],
    79: [317, 6163, 10271, 307627, 49172195536083790769],
    80: [5070721],
    81: [163, 9397, 2462401, 676421558270641],
    82: [2670502781396266997],
    83: [3367147378267, 9512538508624154373682136329],
    84: [226549],
    85: [262533041, 8119594779271],
    86: [57009401, 2182600451],
    87: [4003, 72559],
    88: [617],
    89: [497867, 103733951, 104984505733, 5078554966026315671444089],
    90: [29611, 3762091],
    91: [547, 14197, 17837, 4262077, 43442141653, 316877365766624209],
    92: [1289, 18371524594609],
    94: [6299, 4855067598095567],
    95: [191, 59281, 63841, 1289981231950849543985493631],
    96: [97, 206209, 66554101249],
    97: [12004721, 846035731396919233767211537899097169],
    98: [197],
    99: [199, 397, 34849],
    100: [60101, 7019801, 14103673319201],
}

@lru_cache(None)
def prime(p):
    return p>=2 and bool(fmpz(p).is_prime())

def read():
    rows={}
    known=set()
    for t in range(1,101):
        R=(10**t-1)//9
        n=R
        factors=Counter()
        for p in sorted(known)+hints.get(t,[]):
            assert prime(p)
            while n%p==0:
                n//=p
                factors[p]+=1
        if n>1:
            assert prime(n)
            factors[n]+=1
        assert prod(factors.elements())==R
        rows[t]=factors
        known.update(factors)
    return rows

def divisors(f,bound):
    # Use two short lists of coprime parts. Each choice of exponents
    # occurs exactly once. Stop a list at the last product <= bound.
    halves = [[1],[1]]
    for p,e in sorted(f.items(),reverse=True):
        a = min(halves,key=len)
        prev = list(a)
        for j in range(1,e+1):
            a.extend(x*p**j for x in prev)
    left,right = halves
    assert len(left)*len(right)==prod(e+1 for e in f.values())
    right.sort()
    for x in left:
        for z in range(bisect_right(right,bound//x)):
            yield x*right[z]

def weights(rows):
    small = {1:[], 2:[2], 3:[3], 4:[2,2], 5:[5], 6:[2,3], 7:[7],
             8:[2,2,2], 9:[3,3]}
    best = []
    tested = 0
    summary = []
    for t,factors in sorted(rows.items()):
        R = (10**t-1)//9
        for digit in range(1,10):
            v = digit*R
            f = factors+Counter([2]+small[digit])
            assert prod(f.elements())==2*v and all(map(prime,f))
            # n(n+1) <= 2v for k>=3. The case n=1 gives v=1 only.
            nmax = (isqrt(1+8*v)-1)//2
            assert nmax*(nmax+1)<=2*v<(nmax+1)*(nmax+2)
            passing = []
            count = 0
            for n in divisors(f,nmax):
                if n==1:
                    continue
                count += 1
                h,r = divmod(2*v//n-2,n-1)
                if r or h<1:
                    continue
                k = h+2
                assert n*((k-2)*n+4-k)==2*v
                passing.append((Fraction(n,k),n,k))
                if n>=k:
                    best.append((Fraction(n,k),t,digit,n,k))
            # Pair each divisor of 2v with its complementary divisor.
            # Exactly half (rounding down) are smaller than their partner.
            # Exclude 1. The possible square root never qualifies.
            assert count==prod(a+1 for a in f.values())//2-1
            tested += count
            hi,n,k = max(passing,default=(Fraction(0),0,0))
            summary.append([t,digit,count,len(passing),n,k,str(hi)])
        print('Digits',t,'index tests so far',tested,flush=True)
    return sorted(best,reverse=True),tested,summary

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so all checks are enabled.')
    rows = read()
    best,tested,summary = weights(rows)
    assert tested==194728547 and len(summary)==900 and sum(r[3] for r in summary)==2185
    assert [(t,d,n,k) for _,t,d,n,k in best]==[
        (3,6,36,3),(4,6,44,9),(2,6,11,3),(2,5,10,3),(2,6,6,6),(1,6,3,3)]
    print('Number of lengths',len(rows),'repdigits',len(summary),'indices checked',tested)
    print('Weight at least 1')
    for w,t,d,n,k in best:
        print(w,t,d,n,k)
    with open('weight-counts.csv','w',newline='',encoding='ascii') as f:
        out = csv.writer(f)
        out.writerow(['digits','digit','indices','solutions_n_ge_2','best_n','best_k','best_weight'])
        out.writerows(summary)
    print('Checked',prime.cache_info().currsize,'different primes.')
