# Small oddities in all 31 even symmetry classes

[Eight-page illustrated note](Manas-Agarwal-Pentacube-symmetries.pdf) · [George Sicherman’s tables](https://sicherman.net/coddities.html) · [Torsten Sillke’s question](https://www.math.uni-bielefeld.de/~sillke/PROBLEMS/poly-sym)

Manas Agarwal with OpenAI Codex

I checked each of the 23 pentacubes in all 31 even symmetry classes. A chiral tile has two entries, one with a single hand and one allowing a free choice at each placement. The occupied cells must be connected by faces and have at least the requested symmetry. The individual pieces need not map to pieces. A single tile counts when it has the symmetry itself.

| Minimum number of copies | 1 | 3 | 5 | 7 | 9 | No solution through 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Entries | 79 | 95 | 87 | 80 | 128 | 430 |

The 469 finite entries are minima within the stated rules. The other entries have lower bound eleven if a solution exists. Several are known to have larger constructions. Many of the smaller examples were known too. These are 899 checks of a table, without a claim of 899 original results.

Three examples illustrate what the counts mean.

* For the half-turn B6, the S pentacube needs nine copies of one hand. I get exactly one minimum tiling. If both hands are allowed, seven suffice and there are 43 minimum tilings of 37 solids.
* For the two perpendicular half-turns of [BC10](https://sicherman.net/c5odd/c5uodd.html), I get five for the flat Z. The solid is a cube of side three with two cells missing. [A standalone check](zed.py) gives both bounds.
* For CD10 the three-piece G tiling has an empty center. The proof takes account of groups that need not fix an occupied cell.

## Reading the files

* [minima.csv](minima.csv) contains all 899 entries. A suffix m allows mixed hands. [pieces.txt](pieces.txt) defines each piece by layers. P07, P08, P09, P10, P12, P13, P15, P16, P17, P20 and P22 are K, E, S, J, M, B, Q, H, A, R and G in [Sicherman’s notation](https://sicherman.net/c5nomen/index.html).
* [solutions.txt](solutions.txt) gives one example per finite entry. A line gives the group, piece, number of copies and five integers per tile. Each encodes x + 111y + 111²z, in balanced digits from −55 to 55. To decode a coordinate, take (value + 55) mod 111 minus 55. Subtract that coordinate and divide by 111, then repeat. Orientations of the group and the figures may differ by a rigid change of axes.
* [census.csv](census.csv) and [twofold.txt](twofold.txt) give the minimum counts and full list for E4, F5, B6 and C4. In the count of 13,341 tilings, equivalence is within each row. No axis or mirror is marked. The exact columns count those minimum tilings and solids having only the specified symmetry and the identity. The maximum column gives the largest number of minimum tilings of one solid. [The companion search](../point-symmetric-pentacubes/) handles K6 separately.
* [effort.csv](effort.csv) records the first program’s outcomes for the other 26 classes. Calls count the recursive branches, including leaves reached through them. A direct test of a root tile or a final tile need not call the branch function. Calls depend on the order of the tests.

## Run the checks

Python 3.10 or later suffices for the witness checks. Run without optimization, in this folder.

```text
python zed.py
python auditall.py
python auditall.py --lists
```

The last command also checks the size, handedness, disjointness, connectivity and symmetries of all 13,341 tilings, tests for equivalent duplicates, and compares the counts to the table. These checks verify the examples and compare the records. The negative results need the searches below.

## Reproduce the searches

Compile the four programs with a C++20 compiler. The example uses a shell on a machine with a native compiler. On Windows use executable names ending in .exe.

```text
c++ -std=c++20 -O3 -march=native all.cpp -o all
c++ -std=c++20 -O3 -march=native exclude.cpp -o exclude
c++ -std=c++20 -O3 -march=native single.cpp -o single
c++ -std=c++20 -O3 -march=native reduce.cpp -o reduce
python replay.py lower
python replay.py large
python replay.py twofold
```

The commands write intermediate text files in this directory. The three runs can be done separately. Allow time for the nine-piece cases. For K6 see the companion search linked above.

* `lower` rebuilds placements using quarter turns and checks 714 lower bounds for the 26 groups of order above two. A single run through the largest excluded order also tests all smaller odd orders, using every possible placement at the anchor. The 40 remaining entries for these groups have a one-tile solution. This run tests no positive entry at its claimed minimum.
* `large` regenerates the 23 shapes, removes equivalent choices of first tile and runs the search through nine for the 26 larger groups. It stops at the first example for each piece and group. The checker compares all successes and exclusions to the stored outcomes and tests the resulting witnesses. The replay fails if the node budget is exhausted.
* `twofold` runs two full enumerations at the first possible odd size for each reflection or half-turn case and compares both canonical lists to the stored list. The second program starts at the first occupied fixed cell in its integer order and always chooses the greatest missing cell. The first program can also choose a required cell with few available neighbors. Their bases are 101 and 111 respectively.

The note proves the choice of anchors, the finite bound on translations and the early stopping rule. Below are additional details of the pruning used in the programs.

1. If choices of the first tile differ by a symmetry that conjugates the target group to itself and preserves the permitted placements, the two branches are equivalent. One may also translate between fixed cells on the same first tile. For the two exceptional groups the first program uses the direct list of anchors.
2. The union of all images of the placed tiles gives a lower bound on the final volume. In the twofold case a new required cell forces its mate unless the mate has already been used. The tests charge an orbit only once.
3. On the required cells put an edge between two when the difference of their coordinates occurs in a permitted tile. A tile can cover only a clique. An independent set of size above the remaining number of tiles excludes a branch. Assign each vertex of degree d weight 1/min(5, d + 1). A tile covering h required cells has weight at most h times 1/h, so the sum of weights also bounds the number of tiles needed. The code uses units of 1/60. If even the closed neighborhood of a required vertex plus all free places is too small for a tile, the branch fails.
4. A tile spans at most four grid steps. Starting on an existing orbit adds at most four to the largest absolute coordinate. The boundary step in the exceptional cases can add one more. One can choose anchors within eleven of the origin in each coordinate. When the first program recenters the whole first tile along the FF4 diagonal, its coordinate span is at most 22 + 4, so all its cells remain within fifteen. Thus 11 + 4 + 8·5 = 55 suffices through nine. For the ordinary second search 4·9 = 36 suffices. Translated coordinates in the canonical lists have span at most 44.

The notes and diagrams are CC BY 4.0. The programs are MIT licensed. OpenAI Codex helped design the searches, check the results and prepare the text, diagrams and code.
