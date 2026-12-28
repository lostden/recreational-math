# Tiling the edges of solids

[Six-page note and diagrams](Manas-Agarwal-Pentaedges.pdf) · [Alexandre Muñiz’s problems 22–24 and the follow-up questions](https://puzzlezapper.com/blog/2011/04/pentaedges/)

Each answer uses all twelve connected simple graphs with five edges. Each letter A through L has the same meaning on every board. The key is on page 4.

| Problem | Solution classes | What counts as the same |
|---|---:|---|
| 22. Two icosahedra, three colors | 58,608 | Independent symmetries, swapping boards and renaming colors together |
| 23. Four pentagonal dipyramids | 95,176 | Independent symmetries and permutations of the four solids |
| 24. Triangulated cube without crossings | 7,219,588 | The 16 graph symmetries, all preserving or reversing the circular orders |

The last page answers the questions from Bryce Herdt and Alexandre Muñiz in the comments. With a pentagon and a center, exactly one partition into four triples avoids self-crossings. The same edge assignments can also work on two nested triangles with each pair of pieces crossing once.

## Small checks

Run from this folder with Python 3.10 or later and no external packages. Leave assertions enabled.

```sh
python check.py
python k6.py
```

The first command checks the complete edge lists, finds the twelve graph types by vertex permutations, checks the colors, tests all 22 circular orders and independently counts the dipyramid tilings. The second enumerates the follow-up drawings. A row such as `AHK AAAKKKHHKHKAAHH` lists the piece on each of the 15 edges in lexicographic order, starting with 01 and ending with 45.

Files `found22.txt` to `found24.txt` give the problem number, letter and edge mask of each piece. Use the sorted undirected edges in `graphs.py`, starting at bit 0. For 22 the first six pieces are one solid, the next six the other. Consecutive pairs have matching colors. For 23 the groups of three are consecutive.

## Finding the examples

```sh
python graphs.py
c++ -std=c++20 -O3 tile.cpp -o tile
./tile 22
./tile 23
./tile 24
```

The first command builds 13,404, 1,928 and 102,264 connected five-edge placements respectively. It uses the multiset of endpoint degree pairs after checking that this distinguishes all twelve types. `tile` can choose a different valid placement if its sort handles ties differently.

## Counting the tilings

```sh
python icosa.py
c++ -std=c++20 -O3 count22.cpp -o count22
./count22
./count22 plain
python cubeGroup.py
c++ -std=c++20 -O3 count24.cpp -o count24
./count24
./count24 full
```

The larger runs may take an hour or more. `icosahedron.csv` gives the 587 possible sets of six types and counts before and after quotienting by the group of order 120. In the two runs, the first two columns of `orbit.csv` and `direct.csv` should agree row by row. A set of letters is stored as a decimal bit mask with A in bit 0. The first run chooses least representatives under the group. The second uses the opposite edge as pivot and counts without symmetry reduction.

On the cube, the solver rules out any two pieces that alternate at a vertex. After a placement, split the incident edges into gaps between its ends. A remaining piece must stay in a single gap at any vertex it uses. A connected component of the remaining edges under these contact restrictions must have size divisible by five. The first run takes one representative from each of four orbits of H placements. The second takes all 64 starts and searches down to the last piece. The per-start totals appear in `cube-counts.txt` as pairs of edge mask and number of completions. Their sum is 115,513,408.

Submitted by Manas Agarwal. OpenAI Codex found the constructions, developed the counting programs, ran the checks and helped prepare the note and diagrams.
