# Completing every three-row case

For the [June 2003 multiple-matrices question](https://erich-friedman.github.io/mathmagic/0603.html), consider widths from 11 through 900. Define B(w) as the largest positive d that is not divisible by 10 and satisfies

    floor(999/d) − floor(99/d) ≥ w.

This counts the three-digit multiples available as columns. A multiple of ten would make the last column zero, so B(w) is an upper bound. No width over 900 is possible.

**The maximum equals B(w) except at the six widths below.**

| Width | B(w) | Exact maximum |
|---:|---:|---:|
| 14 | 66 | 64 |
| 20 | 45 | 44 |
| 26 | 35 | 34 |
| 33 | 27 | 26 |
| 34 | 27 | 26 |
| 50 | 18 | 17 |

## Why the upper bound drops

At width 14, divisibility by 66 forces all 14 available columns. The sum of their hundreds digits is 70. The first row would have to be divisible by three, which is impossible. For divisor 65, all three digits of the last column would have to be 0 or 5. None of 500, 505, 550 or 555 is divisible by 65. The same last-column argument excludes divisor 35 at width 26.

At widths 20 and 50, the candidate divisors 45 and 18 respectively force every available column. The sums of the hundreds digits are 103 and 250 respectively. Neither is divisible by three.

There are 34 three-digit multiples of 27. Their hundreds, tens and units digits sum to 171, 156 and 159 respectively. At width 34 the tens sum is not divisible by nine. At width 33, the single omitted column would have to have digits congruent to 0, 3 and 6 modulo nine. With no leading zero, only 936 could work. But 936 is not divisible by 27.

## Attaining every bound

Run `node three.cjs` with Node.js 18 or newer. No packages are required. The program constructs and checks a witness for each of the 890 widths. Add `--maxima` for the table or `--show` for all three row strings at every width. The smaller sizes are covered by verify.cjs and results.json.

The program computes the upper bound separately from the construction. For the lower bound it tries reproducible permutations of the available columns and chooses two final columns to complete the first two row multiples. Because each column is a multiple of d, the sum of 100 times the first row, 10 times the second row and the third row is a multiple of d. The third row is therefore automatically a multiple too.

The independent check reconstructs all columns from each returned grid, tests lengths, leading digits and global distinctness, and computes the exact greatest common divisor of all lines using arbitrary-precision integers. A failed search stops the program with an error. It never lowers a claimed maximum.
