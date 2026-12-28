# One copy of every heptomino

**Manas Agarwal** with OpenAI Codex, 28 December 2026

[Illustrated proof](Manas-Agarwal-Heptominoes.pdf) · [Where the problem comes from](https://puzzlezapper.com/aom/mathrec/polycover.html) · [All counts by piece size](counts.csv)

A succinct common superform contains exactly one placement of each of the 108 free heptominoes. A placement is a set of seven squares. Placements of different heptominoes can overlap. Separate pieces can be moved far apart.

I get **150 ≤ M ≤ 164** for the minimum total area. The upper example uses 19 pieces. Page 2 of the note marks all 108 placements.

## Why the three record pieces do not help

I counted 3,942,974 connected pieces of at least seven squares with no repeated heptomino, up to translation, rotation and reflection. A smallest answer cannot use any of the following pieces.

| Requirement | Choices for that piece | Smallest total area | Pieces in the attached example |
| --- | ---: | ---: | ---: |
| Most heptominoes per square, 44 on 12 | 1 | 213 | 27 |
| Most heptominoes, 65 on 25 | 1 | 254 | 33 |
| Most squares, 31 | 80 | 219 | 26 |

The 25-square result has a short separate proof. After that piece is chosen, only ten possible eight-square pieces remain. None extends to nine. Five pairs of incompatible choices bound the total saving by 72 squares. A choice of five reaches it.

## Quick checks

Use Python 3.10 or later and leave assertions on. These three programs need only the standard library.

```sh
python witness.py
python conditions.py
python local.py
```

The first checks all placements from the 19 pieces and checks the three example pieces on page 3. The second checks the three larger covers. The third verifies the short argument on page 4 by growing the remaining heptominoes.

## Exhaustive checks

Use a 64-bit C++20 compiler supporting unsigned 128-bit integers. For example, use Clang or GCC. Work in this directory. Generated binary data should be used on the machine that made it.

```sh
c++ -O3 -std=c++20 pieces.cpp -o pieces
c++ -O3 -std=c++20 sized.cpp -o sized
c++ -O3 -std=c++20 cover.cpp -o cover
./pieces
./sized
python extract.py
./cover
```

The enumeration writes `pieces.dat`. Its five integer columns before timing should match `counts.csv`. The search grows all free heptominoes by one neighboring square at a time. A tree of rooted placements tests every new occurrence. The first column of coordinates is the row. Each normalized shape is sorted in row-major order, taking the lexicographically least image under the eight symmetries. The 108 seven-cell shapes in this order index the bits in a set of types.

The program `sized` checks the three conditional minima in the order 219, 254, 213. The 80 pieces of size 31 have 46 distinct sets of types. It starts with a required piece and examines all possible completions. Missing types that have only their own seven-square piece left are charged immediately. It divides each cost among the types on a piece, then raises prices without exceeding any cost. These integer lower bounds let it stop branches that cannot improve the best complete answer.

The last command is the longer calculation. It exhausts 3,077,665 first choices with at least six types. Cases with a given maximum number of types can be run separately, for example `./cover 15`. All integers from 6 through 65 must be checked. A short first pass has a limit of 95 nodes. If that is reached, the case is searched again without the limit.

The optional speedups in the algorithm do not require an optimization package to verify the proof. The initial and extra prices in `start.txt` and `prices.txt.xz` are suggestions. For each of 53,323 first pieces the second file lists the high and low words of its mask, then 108 integer prices in units of 1/65536. The checker recomputes the inequalities. For the other cases `price_cut.h` uses a numerical step size to choose candidate prices, but computes the actual lower bounds and every exclusion with integers. Page 6 gives the two price arguments.

Expected final line from `./cover`

```text
All cases checked. No cover with fewer than 150 cells.
```

The files include the proofs and explicit examples. The exact unrestricted minimum remains open here. I used OpenAI Codex to design and implement the searches, verify the examples and prepare the diagrams. The code is covered by the collection’s MIT license.
