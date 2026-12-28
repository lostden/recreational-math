# Consecutive primes in a 9 by 9 square

[Two-page note](prime-grid.pdf) · [Problem 72 at Prime Puzzles](https://www.primepuzzles.net/problems/prob_072.htm)

Both questions are open in this note. If all 49 ordinary 3 by 3 subsquares have the same sum, the number of primes congruent to 1 modulo 3 must be a multiple of 9. The first block passing this and the total-sum condition starts at 2351. The note proves the restriction, including the case where no conditions are imposed on whole lines.

If we also require a pandiagonal magic square, there is no solution with largest prime at most 10¹². The proof uses a finite computation. Both checks discard blocks using necessary conditions, so a block that passes would still require further work.

## Reproduce the tests

Run `python small.py` for the first block that passes the two general tests. To run the pandiagonal test with no external library, use a C++17 compiler.

```sh
c++ -std=c++17 -O3 checkpan.cpp -o checkpan
./checkpan 1000000000000
```

This is a long check. A shorter test, `./checkpan 1000000000`, sees 50,847,534 primes and 532 blocks after the residue tests. The number of complete blocks equals the prime count minus 80.

| Test | Blocks through 10¹² |
| --- | ---: |
| Complete blocks of 81 consecutive primes | 37,607,911,938 |
| Total divisible by 27 | 1,392,872,419 |
| Extra residue and average conditions | 611,427 |
| Two triples through each prime | 47 |
| A 3 by 3 array of equal row and column sums through each prime | 0 |

Each prime must occur in an array of nine distinct values with the stated line sums. The checker puts the tested prime in the upper left by permuting rows and columns. Its two triples specify the top row and left column up to row and column swaps and transposition. It tries each middle entry and completes the array by subtraction. The test permits overlap between arrays and therefore never rejects a block simply for having too many arrangements.

The alternative check uses [primesieve](https://github.com/kimwalisch/primesieve) and enumerates additive arrays directly. Subtract the smallest entry from each row and column coordinate, so the nine entries are the minimum plus the sums of one term from (0, a, b) and one from (0, c, d). Sort each list and transpose to arrange a < c. The target sum of any transversal determines d once the minimum, a, b and c are chosen. Check whether all 81 primes occur somewhere in the resulting arrays.

```sh
c++ -std=c++17 -O3 diagonal.cpp -lprimesieve -o diagonal
./diagonal 1000000000000
```

The counts at the first three stages agree. The additive-array test also leaves zero blocks. The two programs use different sieves and different tests after the residue stage.

Manas Agarwal with OpenAI Codex. The code is MIT licensed. The note and table are CC BY 4.0.
