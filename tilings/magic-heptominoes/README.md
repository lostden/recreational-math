# Four exceptions in Magic Heptominoes

**Manas Agarwal with OpenAI Codex · 28 December 2026**

[Two-page proof](Manas-Agarwal-Magic-heptominoes.pdf) · [All the fillings](Manas-Agarwal-Magic-heptominoes-fillings.pdf) · [Data for the 108 shapes](fillings.csv)

[Kate Jones’s Magic Heptominoes](https://www.gamepuzzles.com/mag-hept.htm) asks which five shapes beyond the 16 long ones cannot be filled with consecutive sums. I get **four**, under the convention that a line is a maximal uninterrupted horizontal or vertical run of at least two squares. A gap ends a run. Rotations and reflections give the same shape.

The difference is shape 47 in the linked table. Try interchanging the two middle rows of the third figure across the top of the original diagram.

```text
1 . .       1 . .
5 7 .       4 7 .
6 2 4       5 2 6
. 3 .       . 3 .
```

The four sums on the left are all 12. Those on the right are 10, 11, 12 and 13. This shape has four equal-sum fillings and 54 consecutive-sum fillings in its fixed orientation.

| Type | Shapes |
| --- | ---: |
| Both, counting the straight piece | 34 |
| Consecutive sums only | 54 |
| Equal sums only | 0 |
| Neither | 20 |
| Total | 108 |

The four short exceptions are numbers 15, 30, 31 and 74 in [the table](fillings.csv). The note proves their impossibility by hand. The other 16 exceptions each have one run of at least five squares and all other runs of length two. Their sums skip 14.

## Reproducing the classification

From this directory, run either check. They require only standard libraries. Each tests the 5,040 permutations of 1 through 7 on each of the 108 free heptominoes. In a CSV drawing, a dot is an empty square, a slash separates rows and a dash means no filling exists. For each shape the totals count distinct label assignments on the displayed cells, including symmetric copies. Numbering starts at one in the lexicographically sorted list of canonical coordinate sets.

```sh
python3 magic7.py > test.csv
diff -u fillings.csv test.csv
c++ -O3 -std=c++17 rectangle.cpp -o rectangle
./rectangle 7 > second.txt
```

[The Python check](magic7.py) grows connected sets one neighbor at a time. Any connected shape can be grown by following a spanning tree. [The C++ check](rectangle.cpp) tries every subset in every possible tight bounding rectangle and checks connectivity. A connected shape of size *n* has width plus height at most *n* + 1, since each new square next to an old one extends the rectangle by at most one unit. The two programs independently give the same shape, equal-sum count and consecutive-sum count for all 108 entries, totaling 544,320 assignments per check.

Kate Jones posed the problem for Gathering for Gardner VII. The diagrams here were drawn from the enumerated coordinates. Manas Agarwal maintains the collection. OpenAI Codex found the solutions and arguments, wrote and ran both programs and prepared the notes. Original software is MIT licensed. The original notes, diagrams and data are CC BY 4.0.
