# The Prime Queen Attacking Problem

**Manas Agarwal**, with assistance from **OpenAI Codex**

Number the squares in the order a knight visits them, starting at 1 and visiting each square exactly once. Put a queen on any square. How many prime numbers can she attack along her row, column and diagonals? Her own square does not count.

G. L. Honaker, Jr. posed the problem in 1998. Mike Keith published these four diagrams in the [December 2026 update](https://www.cadaeic.net/primeq.htm#:~:text=2026%20December%20Update) to [his notes on Cadaeic.net](https://www.cadaeic.net/primeq.htm). The update credits me for the results and illustrations and acknowledges OpenAI Codex.

| Board | Primes attacked | Primes missed |
| --- | ---: | --- |
| [11 × 11](prime-queen-11x11.png) | 29 of 30 | 7 |
| [12 × 12](prime-queen-12x12.png) | 32 of 34 | 61 and 109 |
| [13 × 13](prime-queen-13x13.png) | 37 of 39 | 29 and 47 |
| [19 × 19](prime-queen-19x19.png) | 53 of 72 | 19 primes, including 19 |

The 11 × 11 and 12 × 12 tours improve Jacques Tramu's earlier scores of 24 and 25. Both new scores reach the upper bound. The 12 × 12 tour also closes, which means the knight can jump from the last square back to the first.

[![The 11 × 11 tour. A queen on 99 attacks every prime except 7.](prime-queen-11x11.png)](prime-queen-diagrams.pdf)

## What the checks establish

* **Square boards.** The supplied tours reach the bound for each side from 5 through 200. For every even side in that range there is a closed tour reaching the bound. Whether this continues for every larger board remains open.
* **Perfect rectangles.** A perfect tour lets the queen attack every prime. Up to rotation there are 28 non-square rectangles with this property. For short side 3 the long sides are 4, 7, 9 and 11. For short side 4 they are 5, 6, 7 and 8. For each short side from 5 through 9, every larger side through 11 works.

The [proof and tables](prime-queen.pdf) explain the upper bounds and exclusions. The [four diagrams](prime-queen-diagrams.pdf) are also available together. The [score table](prime-queen-scores.csv) gives the queen's position and whether each example closes.

## Replay a tour

Run the first command in this folder to print the 11 × 11 board and check its score. The second checks all 572 supplied tours. Use Python 3.10 or later with assertions enabled.

```sh
python prime-queen-checks.py 11 11
python prime-queen-checks.py
```

[All credited pages](../../CREDITS.md#published-contributions)
