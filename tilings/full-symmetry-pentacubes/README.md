# How small can a pentacube oddity with full symmetry be?

[Proof and all the layer diagrams](Manas-Agarwal-Full-symmetry-pentacubes.pdf) · [Results](summary.csv) · [George Sicherman’s catalogue](https://sicherman.net/c5odd/index.html) · [Original question](https://math.stackexchange.com/questions/4587322/which-pentacube-oddities-can-be-solved-or-improved)

Manas Agarwal with OpenAI Codex

I get **23 exact minima**. The sizes of those examples already appear in Sicherman’s catalogue. The point of this calculation is the lower bounds. The drawings are from the coordinate files in this folder. See the catalogue for earlier work, including Torsten Sillke’s cubes, Philip Secker’s F and Mike Reid’s independent M.

There are 23 pentacubes up to reflection. Each of the six chiral pieces gives two questions. A single hand is fixed throughout in one question, and either hand is permitted at any step in the other. Only the union must be invariant under all signed permutations of the axes. Face connectivity is required. Holes are permitted.

The minimum column links to the placements. A blank minimum in the CSV means the calculation supplies only a lower bound, even if someone has already constructed a larger example. The final two columns count candidates after the initial checkerboard and local placement tests, then cases passed to the separate arithmetic and SAT checks.

| Piece | Key | Minimum | Excluded through | Candidates | Residuals |
| --- | --- | ---: | ---: | ---: | ---: |
| E (either hand) | P08m | [21](witnesses/P08m-21.txt) | 19 | 8 | 0 |
| J (either hand) | P10m | [21](witnesses/P10m-21.txt) | 19 | 10 | 0 |
| I | I | [25](witnesses/I-25.txt) | 23 | 55 | 0 |
| L | L | [25](witnesses/L-25.txt) | 23 | 124 | 0 |
| Y | Y | [25](witnesses/Y-25.txt) | 23 | 86 | 0 |
| P | P | [25](witnesses/P-25.txt) | 23 | 31 | 0 |
| N | N | [25](witnesses/N-25.txt) | 23 | 50 | 0 |
| E (one hand) | P08 | [25](witnesses/P08-25.txt) | 23 | 42 | 0 |
| J (one hand) | P10 | [25](witnesses/P10-25.txt) | 23 | 49 | 0 |
| V | V | [27](witnesses/V-27.txt) | 25 | 55 | 0 |
| M | P12 | [27](witnesses/P12-27.txt) | 25 | 2 | 0 |
| F | F | [33](witnesses/F-33.txt) | 31 | 233 | 0 |
| H (either hand) | P16m | [33](witnesses/P16m-33.txt) | 31 | 149 | 1 |
| R (either hand) | P20m | [33](witnesses/P20m-33.txt) | 31 | 186 | 3 |
| B | P13 | [37](witnesses/P13-37.txt) | 35 | 605 | 0 |
| Q | P15 | [37](witnesses/P15-37.txt) | 35 | 287 | 1 |
| G (either hand) | P22m | [37](witnesses/P22m-37.txt) | 35 | 324 | 0 |
| A | P17 | [39](witnesses/P17-39.txt) | 37 | 348 | 1 |
| H (one hand) | P16 | [45](witnesses/P16-45.txt) | 43 | 3,882 | 1 |
| R (one hand) | P20 | [45](witnesses/P20-45.txt) | 43 | 4,518 | 3 |
| U | U | [51](witnesses/U-51.txt) | 49 | 33,713 | 10 |
| K | P07 | [51](witnesses/P07-51.txt) | 49 | 143,628 | 20 |
| S (either hand) | P09m | [51](witnesses/P09m-51.txt) | 49 | 18,609 | 10 |
| T | T | open here | 67 | 39,380,988 | 21 |
| W | W | open here | 59 | 221,960 | 5 |
| Z | Z | open here | 65 | 2,566,052 | 13 |
| S (one hand) | P09 | open here | 67 | 1,834,302 | 5 |
| X | X | open here | 91 | 6,625,518 | 0 |
| G (one hand) | P22 | open here | 87 | 68,978,320 | 233 |

## Quick checks

Run `python repeat.py` with Python 3.10+ and assertions enabled. It uses the standard library to check all 23 witnesses. Each line in a witness is one piece, with five triples written as x,y,z. No two cells may overlap. The checker tests the allowed orientations, face connectivity, full symmetry and the number of tiles. It also compares the totals in [orders.csv](orders.csv) with the list of [cases left by direct search](hard-cases.txt). A check of those totals alone does not certify any negative answer.

The first field after a key in [pentacubes.txt](pentacubes.txt) is the order of the allowed symmetry group, not the number of distinct orientations. For an achiral piece all reflected positions can be obtained by rotation. For a chiral piece the `m` suffix permits reflections.

## Recompute the exclusions

Compile the C++20 enumerators in this folder, then install python-sat and choose a calculation. On Windows name the executables `allshapes.exe` and `support.exe`.

```sh
c++ -std=c++20 -O3 -o allshapes allshapes.cpp
c++ -std=c++20 -O3 -o support support.cpp
python -m pip install python-sat
python repeat.py minima
python repeat.py others
```

The first run checks the 370 smaller odd orders for the 23 exact minima. The second run can take many hours. To check a single entry try `python repeat.py P09m`. For a smaller test of the one-handed G case use `python repeat.py P22 --hi 63`. The command `python repeat.py saved` only rechecks the residual boards, without rerunning the generator. The scripts take no earlier SAT verdicts on trust.

Each run compares the supported, checkerboard and local candidate counts with [orders.csv](orders.csv). These columns count sets of orbits, not solutions. The direct exact-cover search passes unresolved boards to the second program. The direct search limit `--nodes` can be changed. This changes the node and residual counts. Different C++ libraries can change the order too. The initial limits for the minima were 1,250,000 calls per solid. The other runs used a range of limits. A full run solves all remaining boards with fresh placement lists and no conflict limit by default. If a conflict limit is set, any unresolved case fails the check.

The algorithm is on pages 2 and 3 of the note. In `allshapes.cpp` each orbit representative is encoded by a triple of nonnegative coordinates in base 86. The array for individual cells has side 177, sufficient for the radius bound of 77 plus all offsets in a pentacube. The specialized G program `support.cpp` includes `independent.cpp` and uses the reflected reference hand. Reflection of the whole solid exchanges the hands and preserves full symmetry. The residual solver uses the hand specified in `pentacubes.txt`. Every placement preserves handedness in the one-handed cases.

I used OpenAI Codex as co-contributor to design the enumeration and proof, find the examples, run the independent checks and prepare the diagrams. The text, drawings and coordinate files are CC BY 4.0. Code is MIT licensed.
