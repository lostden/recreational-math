# The smallest odd box for A and G

[Proof and drawings](Manas-Agarwal-A-G-odd-box.pdf) · [Coordinates](AG117.txt) · [George Sicherman’s table](https://sicherman.net/c5box2/c5oddbox2.html)

Manas Agarwal with OpenAI Codex

I found a **5 × 9 × 13 box with 80 A and 37 G pentacubes**. All 37 copies of G use the same hand. This gives 117 for row A, column G, marked with a question mark on 28 December 2026.

The first line of the coordinate file gives the dimensions. Each line after that gives one piece and its five cells in layer, row and column order, starting at zero. The first piece after the header is number 1 in the drawings.

## Why 117 is the minimum

Pair opposite triples of coordinate parities. In either piece two pairs cancel, leaving a single cell, called the pivot. In an odd box with sides a ≤ b ≤ c the sum of the four absolute differences between opposite color counts cannot exceed the number of pieces. The signed sum is bc, so a ≥ 5.

When a = 5 every pivot must lie in an even layer. Every piece cuts its pivot layer in an L tromino. Its other two cells lie in adjacent layers. In particular 3 divides bc, and an odd number of G pieces must span both odd layers. In this box they are 93, 94, 95, 104 and 117. The same observation rules out any five-layer odd box for A alone.

Among 212 smaller odd dimension triples of volume divisible by five, only 5 × 9 × 11 survives. There the four differences are 50, 27, 22 and 0. The last color pair admits no pivot. Of the proper rotations and translations that fit, 3,936 placements remain. Two exhaustive checks both rule out a tiling.

## Reproduce the result

```sh
python check.py
python -m pip install python-sat
python exclude.py
python grouped.py
```

Use Python 3.10 or later with assertions enabled. The first command uses the standard library. It checks rotations by signed axis permutations and quarter turns, verifies all 585 cells exactly once and checks the dimension filter. The last two programs use CaDiCaL through python-sat, tested with version 1.9.dev27, with no time or conflict limit.

* [Direct search](exclude.py) requires one placement per cell and at least one of each type.
* [Grouped search](grouped.py) generates the placements by signed permutations and counts colors directly. Each of the 960 distinct L trominoes has a variable recording whether one of its placements is used. The even layers require one L per cell and the odd layers require one placement per cell.

I used OpenAI Codex as co-contributor to work out the parity argument, find the tiling, write and run the checks and prepare the drawings. Text, diagrams and coordinates are CC BY 4.0. Code is MIT licensed.
