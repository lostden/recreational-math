# An odd cake with 45 R pentacubes

[George Sicherman’s table](https://sicherman.net/c5cake/index.html) credits Manas Agarwal, with OpenAI Codex, for the smaller R cake of 45 pieces.

[Proof and five numbered layers](Manas-Agarwal-R-odd-cake.pdf) · [Coordinates](cake-R-5-45.txt) · [George Sicherman’s table](https://sicherman.net/c5cake/index.html)

Manas Agarwal with OpenAI Codex

The table listed 651 for R on 28 December 2026. I get **45**, and the search below rules out every smaller odd cake. Take five copies of a 7 × 7 square with the four corners deleted. A single hand of R covers all 225 cells. The missing columns matter. This gives no solution of the separate rectangular box problem.

Each line after the header gives the five cells of a piece, in column, row and layer order. The R model is (000, 001, 011, 012, 101), with each digit one coordinate. Reflecting the entire cake works for the opposite hand.

## Reproduce the result

Run these commands with Python 3.10 or later and assertions enabled.

```sh
python cakecheck.py
python leastcake.py
```

The first checks the witness. The second needs only the standard library and takes a few minutes. It generates all connected square-symmetric bases, allowing holes, by adjoining orbits along edges. It uses the full cell sets for deduplication. It checks all 5,314 eligible base and height pairs, discards 4,103 by parity and 781 because some cell has no placement, and solves 430 exact covers by branching on an uncovered cell. A cell with just one choice may be processed before a later cell with no choices. The search finishes after 4,985,808 recursive calls, with no solutions. No time or node limit is used.

## Second calculation

```sh
python -m pip install python-sat
python bases.py P20 1 43
```

P20 in [pentacubes.txt](pentacubes.txt) is R. This calculation uses a different base generator, rotations by quarter turns, and a Boolean satisfiability solver. The frontier recursion chooses each new orbit once by excluding earlier choices. The code uses a local necessary condition at representatives, then a parity test. This order and the representative test leave **506** cases for the second stage. The search checks 5,314 base and height pairs in all. Each placement has a variable, and each cell requires exactly one of its variables. The piece through the central cell need only be tried up to proper symmetries of the prism. Every one of the remaining cases is impossible. The default solver runs to completion. Any line beginning with `incomplete` would mean the calculation was unfinished.

I used OpenAI Codex as co-contributor to find the tiling, develop the two searches, check the result and prepare the note and drawings. Text, coordinates and drawings are CC BY 4.0. Code is MIT licensed.
