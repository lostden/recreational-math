# The smallest odd boxes for G and R

[Proof and drawings](Manas-Agarwal-G-R-odd-boxes.pdf) · [Sicherman’s odd boxes](https://sicherman.net/c5box2/c5oddbox2.html) · [Ordinary boxes](https://sicherman.net/c5box2/c5box2.html) · [The R entry](https://sicherman.net/c5box/c5oddbox.html)

Manas Agarwal with OpenAI Codex

There were two question marks for G with R in the odd box table on 28 December 2026. Both pairs work. I keep R fixed throughout. A mirror image of the entire box interchanges G′ with G and R with R′ simultaneously.

| Table entry | Smallest odd box | Contents in the file | Smallest box without the odd restriction |
| --- | --- | --- | --- |
| G + R | [5 × 7 × 11](GR77.txt), 77 | 16 G and 61 R | [5 × 6 × 9](GR54.txt), 54 |
| G + R′ | [5 × 9 × 9](GprimeR81.txt), 81 | 21 G′ and 60 R | [2 × 10 × 10](GprimeR40.txt), 40 |

The ordinary sizes were known. They also identify the relative hands in the odd table. Two nonplanar pieces need thickness at least two. Of the two choices of hands only the second one admits a box of volume 200. The [91-piece box](GprimeR91.txt) is an additional example using the same choice in a different shape.

## Two changes to an all-R box

Mike Reid reported the size 5 × 7 × 19 for R. [This independent tiling of that size](R133.txt) is drawn on pages 4 and 5. I am not claiming priority for the size or claiming it is Reid’s arrangement. I found the odd pairs first by changing just ten cells of this box.

* [Trade 10](trade10.txt) takes out pieces 10 and 41 and replaces them with one G′ and one R.
* [Trade 56](trade56.txt) starts afresh, taking out pieces 56 and 105 and replacing them with two G.

The first line of a box file gives the dimensions. Coordinates count layers, rows and columns from zero. The first line of a trade file instead gives the two piece numbers being replaced, starting from 1. Each subsequent line of either kind of file specifies a piece and its cells. The three models in [check.py](check.py) fix the handedness.

## Reproduce the results

```sh
python check.py
python -m pip install python-sat
python exclude.py
python ordinary.py
```

Use Python 3.10 or later with assertions enabled. The first command needs only the standard library. It checks every piece against the proper rotations of its model, verifies every cell once and performs the two exchanges. It also checks the parity count on all smaller odd dimension triples.

[exclude.py](exclude.py) generates rotations afresh by quarter turns. Each piece occupies five distinct triples of parities. With coordinates starting at zero there are at most as many all-even cells as pieces. That leaves six smaller odd boxes to exclude below 77 pieces and seven below 81. All placements are listed. Each cell has an at-least-one clause and a sequential counter for at most one placement, and each type must occur. A redundant bound on the number of tiles missing the all-even class is added when at most two can miss it. The solver runs to a decision with no cutoff. This also checks the six volume-200 cases for the first choice of hands. See the [log](odd-and-hands.txt).

[ordinary.py](ordinary.py) applies the same search without the odd-volume condition. The shortest side is between 2 and 6 because its cube is less than 270 and neither piece is flat. The middle side is at most 11 because twice its square is less than 270. There are 67 dimension triples of volume divisible by five below 40 pieces and 109 below 54. After the all-even test, 56 and 95 remain. All are excluded in the [ordinary search](ordinary-boxes.txt).

I used OpenAI Codex as co-contributor to find the constructions, develop and run the searches and independent checks, and prepare the note and figures. The text, diagrams and coordinates are CC BY 4.0. Code is MIT licensed.
