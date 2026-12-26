# Exact finite results for decimal multiple matrices

[Erich Friedman’s June 2003 problem](https://erich-friedman.github.io/mathmagic/0603.html) asks for a rectangular grid of digits with the largest possible common divisor of the numbers read across and down. There can be no leading zeros and all readings must be different. A grid and its transpose have the same readings.

The following maxima are given with the shorter dimension down the left side and the longer dimension across the top. Dashes indicate cases outside this computation. The witnesses are in results.json. Each entry gives the height h, width w, maximum d, and the row strings sol.

| h / w | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 26 | 23 | 19 | 16 | 14 | 9 | 9 | 9 |
| 3 | — | 44 | 134 | 143 | 143 | 136 | 124 | 107 | 89 |
| 4 | — | — | 416 | **787** | **1443** | 1375 | 1078 | 1033 | 823 |
| 5 | — | — | — | 1443 | 3913 | 6875 | 6875 | 6875 | — |
| 6 | — | — | — | — | 14443 | 27525 | — | — | — |

Two maxima improve the values in the June 2003 table. The three blanks for width 7 and heights 4, 5 and 6 are filled. The table above also extends the published dimensions and checks some existing values. The comparison is to that specific page. Priority elsewhere is unverified.

## Two improved grids

For 4 × 5 the published value 494 increases to 787. Reading down gives 1574, 4722, 9444, 5509 and 3148.

~~~
14953
57451
72404
42498
~~~

For 4 × 6 the published value 592 increases to 1443. Reading down gives 8658, 5772, 7215, 1443, 4329 and 2886.

~~~
857142
672438
571428
825396
~~~

## Reproducing the proof

Place verify.cjs alongside results.json and run the following commands with Node.js 18 or newer. No additional packages are required.

- Run `node verify.cjs --witnesses` to test every displayed solution, its exact gcd, all digit lengths, and distinctness.
- Run `node verify.cjs` to test all witnesses and repeat both exhaustive searches for all 31 cases.
- Run `node verify.cjs 4x5 4x6 4x7 5x7 6x7` to check only the two improved entries and the three width-7 blanks.

### Why the search is exhaustive

Since there are w distinct h-digit multiples of d among the columns, wd ≤ 10ʰ−1. For a square use 2wd ≤ 10ʰ−1 because all 2w lines have h digits. Every larger candidate than the claimed maximum up to the appropriate bound is tested, skipping only multiples of ten, which force an all-zero last column, and cases where too few legal multiples exist. The first feasible divisor in descending order is optimal.

**Rows and column prefixes.** For squares and the 5 × 6 and 6 × 7 rectangles, enumerate distinct w-digit row multiples in every order, requiring the first row to have no zeros. After choosing a row, each column has a prefix x with k places left. Its possible final values lie in the half-open interval [x·10ᵏ, (x+1)·10ᵏ). Reject a branch if any of these intervals has no multiple of d. For prefixes of length two, a table of all valid prefixes implements the same test. At depth h all columns are multiples. Check that all h+w readings are distinct. Each legal grid passes every prefix test and hence cannot be lost.

**Two lists of columns.** For the other rectangles, split the w columns after floor(w/2) positions. Enumerate all ordered lists of distinct h-digit column multiples in each half, requiring a zero-free first column in the left half. For a row with left reading x, right reading y and right width t, the required congruence is x·10ᵗ ≡ −y modulo d. Index the left lists by their residues and look up the complementary residues on the right. Only the first h−1 row residues are indexed. The key is compressed into 32 bits, and every list sharing a key is retained. These two choices can admit extra candidates, but cannot discard any compatible pair. Require the two lists to have disjoint columns. Reconstruct each candidate and check all h rows for divisibility and distinctness across all lines.

All arithmetic in the search concerns integers of at most ten decimal digits apart from the intermediate key update, whose magnitude is below 2⁴⁶. They are exact JavaScript integers. The two-digit prefix table uses exact decimal powers. For the ceiling tests, the operands are smaller than 10⁸, so a nonintegral quotient is separated from the next integer by at least 1/d, far more than the rounding error. All final witness gcd checks use arbitrary-precision integers.
