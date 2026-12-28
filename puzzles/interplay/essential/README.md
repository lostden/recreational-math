# How many pieces does a mutual lockout need?

**Manas Agarwal** with OpenAI Codex, 28 December 2026

[Diagrams and proof](Manas-Agarwal-Interplay.pdf) · [Ed Pegg Jr.’s question](https://mathpuzzle.com/unsolved.html) · [All 24,141 classes](positions.txt)

My [earlier note](../interplay.pdf) gives the minimum, counts the smallest and full positions and shows two pieces that can be removed. Here I ask a different question. How often is every piece needed, even in a full position? I give the complete list at all four sizes and two independent ways to count it.

I get **34** as the smallest number of pieces. The example with 17 per color leaves out one hollow cylinder on each side. I also found a full position where all 36 pieces are essential. The four solids of each color stay in the same places in both examples.

A player is locked out when no rearrangement of that player’s entire set can win against the opposing pieces left in place. The defensive position can use fewer than ten pegs, four hollows and four solids per color. The opponent still gets to attack with the full set. I count static positions on the [49-hole board](https://www.rulespal.com/interplay/rulebook). Play order is irrelevant to the test.

| Pieces | Classes | No shared holes | Every piece essential | With board and colors labeled |
|---|---:|---:|---:|---:|
| 16 and 18 | 21 | 5 | 21 | 336 |
| 17 and 17 | 17 | 5 | 17 | 248 |
| 17 and 18 | 1,613 | 289 | 245 | 25,808 |
| 18 and 18 | 22,490 | 2,482 | 802 | 359,136 |

Classes allow all eight symmetries of the square and exchange of the players. The two middle counts are independent. Essential means that removing any one piece releases at least one winning pattern. Every locking side needs all four solids and at least nine pegs.

## Checking the examples

Run these inside the folder with Python 3.10 or later, without `-O`. No packages are needed.

```sh
python check.py
python statistics_check.py
```

The first command prints both boards and a winning line for each red piece removed. The second checks the full list, tests the counting conventions, verifies all deletions and reproduces the table. They check the supplied answers. The enumeration below also proves that none are missing.

Each line of `positions.txt` has six integers. The first three describe one player’s solids, pegs and hollows, in that order. The rest describe the other player in the same order. Bit 0 is A1, bit 6 is G1, bit 7 is A2 and bit 48 is G7.

## Counting from scratch

The two independent searches use C++20 and Python. These shell commands write temporary text files. Use redirection that preserves ASCII or UTF-8.

```sh
c++ -O3 -std=c++20 rows.cpp -o rows
c++ -O3 -std=c++20 independent.cpp -o independent
c++ -O3 -std=c++20 direct.cpp -o direct
./rows 18 > first.txt
python pairs.py first.txt pairs1.txt
./independent > second.txt
./direct second.txt > pairs2.txt
python statistics_check.py first.txt second.txt pairs1.txt pairs2.txt
```

The first search keeps one representative of each solid layout before adding pegs and hollows. It tests the two conditions on page 2. A half-filled column or diagonal is discarded if it has no completion or if the minimum number of pieces required in parallel lines is too large. The Python pairing step expands the symmetries and uses bit sets to find compatible opponents.

The second search starts over with all 231,526 choices of up to four solid positions on a numbered board. It checks each of the three patterns separately, adding rows from the middle out and testing all diagonal lines as soon as they are filled. It finds 93,760 single-color locks. The direct pairing step tests all 4,395,421,920 unordered pairs of distinct numbered boards. Exactly 192,764 are compatible. The two searches give identical lists.

I used OpenAI Codex to develop the line test, find the examples, write and run both counts, and prepare the note and diagrams.
