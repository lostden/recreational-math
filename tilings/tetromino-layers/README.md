# Six squares with 18 holes in common

**Manas Agarwal with OpenAI Codex · 28 December 2026**

[Both stacks of six diagrams](Manas-Agarwal-Tetromino-layers.pdf) · [All boards and independent checker](check.py)

[Ed Pegg Jr. on MathPuzzle](https://mathpuzzle.com/polyom.htm) asks if all 54 tetrominoes with holes can make six 6 × 6 squares with 18 holes going all the way through. The question follows a letter from Ali Muñiz. Here are two solutions.

In the first, the holes are in these positions on **all six layers**. Turn the pattern 180 degrees and the holes fall exactly on the solid cells.

```text
..o.o.
..o..o
...o.o
.o.ooo
.oo.oo
o.o.oo
```

## Checking the stacks

Run `python3 check.py` with Python 3.10 or newer. The data are in the same file. Each block has a pattern of holes followed by six boards shown side by side. Letters A through I label nine pieces within each board, starting over in each layer.

The check tries all connected sets of four cells inside a 4 × 4 square. This includes every tetromino since four connected cells span at most four rows and four columns. Marking any subset of cells, then identifying rotations, translations and reflections, gives the target inventory. A hole stays a hole under these operations.

| Holes per piece | 0 | 1 | 2 | 3 | 4 | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pieces | 5 | 12 | 20 | 12 | 5 | 54 |

Each layer covers all 36 cells with nine connected sets of four. The program checks the full list of marked pieces against the target inventory with multiplicity. There are 108 holes across the pieces, exactly 18 in each of six layers.

To find the examples, I first listed the possible tilings of an unmarked square. For a fixed pattern of holes each tiling gives a set of nine marked types, unless a type occurs twice. The problem then reduces to picking six of those sets with no type in common. The verifier needs only the final arrangements.

Manas Agarwal maintains the collection. OpenAI Codex found the packings, wrote and ran the programs and prepared the figures. The original software is MIT licensed. The original notes, data and diagrams are CC BY 4.0.
