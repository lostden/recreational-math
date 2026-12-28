# Prime islands on a Hilbert curve

Manas Agarwal with OpenAI Codex

[Read the five-page note](prime-islands.pdf) · [Mike Keith’s Problem 74](https://www.primepuzzles.net/problems/prob_074.htm)

Starting at 1, the first 12-square island occurs at order 17. Its smallest prime is **23683151201**, at (125051, 95295). At order 8, starting at 147 gives an island of size 14, and starting at 3933 gives one of size 16. Starting at 36795 also gives 16 at order 6. These examples answer the two existence questions. The general maximum remains open.

At order 21, starting at 1, three other islands of size 13 appear alongside the one near the origin. Their smallest primes are 2224832843459, 4088711108473 and 4930168464227. There are 55 islands of size 12 at this order.

The coordinates start at (0, 0) at the lower left. Only a shared edge counts as contact. The first cell has Hilbert index 0 and the ordinary label at index `d` is `f + 2d`.

## Check the examples

Run `python examples.py` with Python 3.10 or later. It works backwards from a square to its Hilbert index and uses trial division on the label. It repeats the calculation on each edge neighbor until all the surrounding composites are accounted for. Checking these seven examples requires no data files and no grid allocation.

Run `python audit.py` to check every entry in the two coordinate files and the arithmetic identities in the frequency tables. The audit includes primality and boundary checks for every large island listed. It does not enumerate the billions of smaller islands.

| File | What it contains |
| --- | --- |
| [examples.csv](examples.csv) | Every square in the seven diagrams. Each blue square has a least prime factor |
| [large.csv](large.csv) | One seed per island of size at least 12 at each order from 17 through 21, starting at 1 |
| [counts.csv](counts.csv) | Counts by size through order 21, plus all other odd starts through 39 at order 15. The starting cell counts if prime |
| [filtered.csv](filtered.csv) | Order 12 with multiples of the first 2 to 8 primes omitted. Start with the first survivor greater than 1. Only nonzero frequencies appear |

At order 15, the first 1,073,741,824 odd integers include 105,097,564 primes. That is the weighted total of our row. Omitting the starting cell before finding the connected components reproduces the published rows for all nineteen odd starts from 3 through 39. Our table includes that cell.

## Reproduce the counts

Two programs agree, size by size, on all twenty starts at order 15, on order 16 starting at 1, and on all seven filtered grids. Each order adds a factor of four in area. The last few orders are long runs. The commands use GCC or Clang, C++17, and [primesieve](https://github.com/kimwalisch/primesieve) for the first program only.

```sh
c++ -std=c++17 -O3 islands.cpp -lprimesieve -o islands
c++ -std=c++17 -O3 reference.cpp -o reference
c++ -std=c++17 -O3 roam.cpp -o roam

./islands 1 1
./islands 15 1 1 2
./islands 21 1 1 8 12
for f in $(seq 1 2 39)
do
    ./islands 15 "$f" 1 7 12
done
./reference 15 1 39
./reference 16 1 1
for m in 2 3 4 5 6 7 8
do
    ./islands 12 1 "$m" 7 999999
    ./reference 12 1 1 "$m"
done
./roam 8 1 5000001 14
```

- `islands.cpp` reads the primes in order. It combines four subsquares at a time and retains only components meeting the perimeter. Its `COUNT` lines give order, initial parameter, number of filters, prime count, largest size, a seed index for that size and then the counts for sizes 1, 2, …. Each `ISLAND` line gives order, initial parameter, number of filters, size, smallest index, x and y. The optional fifth argument controls the reporting threshold.
- `reference.cpp` uses a separate sieve, a recursive traversal with signed strides, and a bit for every cell. It visits the whole grid by an ordinary flood fill. `REFERENCE` lines give order, start, prime count and histogram. `WHEEL` lines replace the start by the number of filters.
- `roam.cpp` searches many odd starting labels on a smaller square. The example check does not depend on this program.

OpenAI Codex helped with the ideas, programs, computations, checking and diagrams. Code is MIT licensed. The note, data and illustrations are CC BY 4.0 under the repository terms.
