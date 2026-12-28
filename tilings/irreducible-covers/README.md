# Largest irreducible covers

[Four-page note and diagrams](Manas-Agarwal-Maximal-covers.pdf) · [Problem 25](https://puzzlezapper.com/blog/2011/04/maximal-irreducible-contiguous-covers/)

Manas Agarwal with OpenAI Codex

I get the following answers for the three examples in Alexandre Muñiz’s Problem 25. Each cover is connected. Deleting any one unit loses at least one of the twelve required types. A deletion that leaves all twelve types in disconnected components would also disqualify the cover.

| Family | Maximum | Distinct largest covers | Full list |
| --- | ---: | ---: | --- |
| Free pentominoes | 32 squares | 128 | [Square grids](pentominoes.txt) |
| Free hexiamonds | 22 triangles | 1 | [Triangle centres](hexiamonds.txt) |
| Pentaedges | 26 edges | 8 | [Edge lists](pentaedges.txt) |

Muñiz’s [pentomino example](https://puzzlezapper.com/aom/mathrec/polycover.html) has 31 squares. The 22-triangle answer agrees with his hexiamond diagram. His [pentaedges](https://puzzlezapper.com/blog/2011/04/pentaedges/) are the connected simple graphs with five edges. A copy is a subgraph, with no requirement that it be induced.

## Checking the drawings and lists

Use Python 3.10 or later without optimization. No packages are needed.

```sh
python check.py pentominoes.txt
python check.py hexiamonds.txt --tri
python maxcheck.py pentaedges.txt
```

The square lists use a slash between rows. The triangular lists give centres in oblique coordinates with axes 60 degrees apart. The vertices of the triangular lattice are multiples of 3 on both axes. A triangle centre is congruent to (1,1) or (2,2) modulo 3. Edges are pairs of vertex numbers, separated by spaces. Neither graph labels nor the orientation of a figure matter.

## Reproducing the upper bounds

Start in this directory. Compile as C++20. A possible command sequence on a Unix-like system is below. The two larger searches take several minutes on a laptop. Each program prints its candidate list to standard output and progress to standard error.

```sh
python prepare.py
c++ -O3 -std=c++20 enumerate.cpp -o enumerate
c++ -O3 -std=c++20 extremal.cpp -o extremal
./enumerate 32 0 < squares.dat > squares.out
./enumerate 22 0 < triangles.dat > triangles.out
./extremal 26 60 0 > graphs.out
python check.py squares.out
python check.py triangles.out --tri
python maxcheck.py graphs.out
python compare.py
```

The arguments specify the target size and disable optional pruning. The 60 in the last command is the initial upper bound of twelve times five. The reported search sizes are 1,109,056,441, 106,829 and 302,392,104 visits. The raw lists contain 1,024, 12 and 420 answers. Symmetry reduction gives the three counts above. The graph program counts a visit when it processes a partial graph, after the immediate test on adding an edge.

In a partial cover, intersect all copies of each type that has appeared. A unit outside the union of these intersections can become indispensable only through a missing type. Each missing type must use at least one new unit, so it can rescue at most four old units, or five for hexiamonds. Page 3 explains the bound and the full searches.

OpenAI Codex developed the argument, ran the searches, produced the diagrams and helped prepare the note.
