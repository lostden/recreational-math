# Prime magic squares for Puzzle 1294

**Manas Agarwal, with OpenAI Codex**

I constructed the following squares for [Carlos Rivera’s Puzzle 1294](https://www.primepuzzles.net/puzzles/puzz_1294.htm). The [two-page note](prime-squares-1.pdf) explains the method and gives the first five line sums. The files below specify every entry, including the two larger squares of orders 582,096 and 635,526. A verifier can read them directly without running the construction.

* **Type A** uses 1 and the first n² − 1 odd primes.
* **Type B** uses the first n² odd primes.

Rivera posted my submission for the first five squares on [Puzzle 1294](https://www.primepuzzles.net/puzzles/puzz_1294.htm), including the [note](https://www.primepuzzles.net/puzzles/Pu%201294%20MA.pdf), the [checker](https://www.primepuzzles.net/puzzles/Pu1294%20MA.txt) and my account of how I used OpenAI Codex. He says he hasn’t verified the claims. The [verification results](reports.txt) below are from my own checks.

## Download a square

| Type | Order | Entries | Largest prime | Magic sum | ZIP download |
|:---:|---:|---:|---:|---:|---:|
| B | 22,359 | 499,924,881 | 11,035,537,423 | 120,433,087,004,965 | [B22359.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/B22359.zip) (1.4 MB) |
| A | 63,027 | 3,972,402,729 | 96,313,592,413 | 2,969,686,034,462,495 | [A63027.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/A63027.zip) (4.3 MB) |
| B | 98,176 | 9,638,526,976 | 242,614,628,353 | 11,662,393,566,055,654 | [B98176.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/B98176.zip) (7.1 MB) |
| A | 161,153 | 25,970,289,409 | 680,541,804,539 | 53,744,929,229,689,077 | [A161153.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/A161153.zip) (12.2 MB) |
| B | 169,653 | 28,782,140,409 | 757,306,691,299 | 62,967,319,614,681,253 | [B169653.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/B169653.zip) (12.8 MB) |
| A | 582,096 | 338,835,753,216 | 9,783,666,605,473 | 2,796,326,938,733,896,530 | [A582096.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/A582096.zip) (49.5 MB) |
| B | 635,526 | 403,893,296,676 | 11,735,739,473,257 | 3,662,582,627,851,849,780 | [B635526.zip](https://raw.githubusercontent.com/lostden/recreational-math/main/numbers/prime-magic-squares/squares/B635526.zip) (52.3 MB) |

Each ZIP contains a plain text `.msq` file. For perspective, B22359 describes 499,924,881 cells with 22,359 layout triples and 299,256 exchanges.

[Verification results](reports.txt) · [Counts and file digests](manifest.csv) · [Archive check](archive_check.py)

## Verify or read the entries

Download [check.cpp](check.cpp) and unzip a square in the same folder. The checker needs only a C++17 compiler and the standard library. A full check processes every cell and can take a long time.

```sh
c++ -O3 -std=c++17 check.cpp -o check
./check B22359.msq
./check B22359.msq first-three-rows.csv 0 3
```

The first four entries of row 0 are 6313910809, 4711532411, 4868054089 and 481675927. The first command after compilation prints a verification report. The second checks the same square and writes three rows of actual numbers. The last two arguments specify the first row, counted from zero, and the number of rows.

Omitting the two row arguments while naming a CSV requests **the entire matrix**. This needs eight bytes of memory per requested cell as well as the disk space for the CSV. Even the smallest complete CSV takes several gigabytes. Omitting the CSV path entirely verifies the square without allocating that buffer.

The verifier generates odd primes in order with a segmented sieve of Eratosthenes, includes 1 where required, checks the two permutations and all disjoint exchanges, and follows each number to its final location. It checks the number of entries and last prime, adds every row and column, and tests both main diagonals. The target is compared separately with each of the 2n + 2 totals. The standalone checker uses two decimal limbs for each total.

The optional [parallel verifier](parallel.cpp) uses [segments.hpp](segments.hpp), a recent GCC or Clang compiler and [primesieve](https://github.com/kimwalisch/primesieve) (tested with 13.0). It shares the stream of primes when given several files. The first two arguments are the worker count and the exponent for the length of each sieved interval. An interval of length 2²⁷ works well on a desktop.

```sh
c++ -O3 -std=c++17 parallel.cpp -lprimesieve -pthread -o parallel
./parallel 2 27 A161153.msq B169653.msq
```

Running `python archive_check.py` inside this folder verifies the downloaded ZIP and text files against [manifest.csv](manifest.csv). Use `python archive_check.py squares/B22359.zip` for a single archive. The C++ programs do the mathematical verification.

## Exact file format

All indices start at zero. The header is `MSQ1 type n largest_prime magic_sum exchange_count`. The next n lines, in order of k, give three integers `b[k] s[k] c[k]`. Both b and c are permutations of 0 through n − 1. The list s contains shifts between 0 and n − 1.

1. Let P be the specified list of numbers in increasing order. For a cell (i,j) in internal coordinates, set k = (i + j) mod n and u = (i + s[k]) mod n.
2. For even u, set z = u/2. For odd u, set z = n − 1 − (u − 1)/2. Place P[n b[k] + z] at (i,j).
3. Read the exchange records. `D i j` swaps (i,j) with (i+1,j). `R i j` swaps (i,j) with (i,j+1). The records are disjoint and do not wrap.
4. The displayed cell (i,t) is now the cell (i,c[t]) in internal coordinates.

Each k occurs once in each row and column. On its n cells, u runs through a complete set of residues and z is a permutation. Each block is selected exactly once. This accounts for every prescribed number before the exchanges, and the exchanges and column permutation preserve the list.

## Reproduce the construction

[make.cpp](make.cpp) and [primes.hpp](primes.hpp) give the single-process construction. This version stores the candidate differences in memory. Use GCC or Clang with 128-bit integer support.

```sh
c++ -O3 -std=c++17 make.cpp -o construct
./construct 22359 B 20261228 trial.msq
./check trial.msq
```

I used seed 20261228. The other orders take the same arguments with the order and type changed. A rough estimate of prime sizes helps choose the initial column order. Differences in floating-point arithmetic may lead to other layouts. The actual verification uses exact integer arithmetic throughout.

For larger orders [giant.cpp](giant.cpp) reads the prime blocks in batches and stores checkpoints. It includes `make.cpp` and uses `primes.hpp` and `segments.hpp`. Run in a separate working folder so the output cannot overwrite a downloaded square. Keep the same build for gathering and solving.

```sh
c++ -O3 -std=c++17 giant.cpp -lprimesieve -pthread -o giant
./giant gather 2 27 B22359 A63027
./giant solve B22359
./giant solve A63027
```

The procedure searches for exact exchanges. It can fail for a different order or seed. The examples above establish the listed orders individually. They leave open the general question of which admissible orders work.

The programs are under the repository’s [MIT license](../../LICENSE). The original note and square data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit **Manas Agarwal, with OpenAI Codex**. I used Codex to develop the method, write and run the programs, check the results and prepare the note.
