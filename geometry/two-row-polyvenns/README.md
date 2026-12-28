# Two-row polyomino Venn diagrams

[Read the illustrated note](Manas-Agarwal-Two-row-PolyVenns.pdf) · [Question in section 6 of the preprint](https://webhome.cs.uvic.ca/~ruskey/Publications/VennPoly/MinAreaVenn.pdf)

Manas Agarwal with OpenAI Codex

Use each binary word once on a rectangle of height two. Each bit must occupy an edge-connected set. I consider the sets interchangeable and allow the two axis reflections and their composition.

| Sets | All labelings that work | Ignoring renamings | Also ignoring the four orientations |
| ---: | ---: | ---: | ---: |
| 2 | 8 | 4 | 1 |
| 3 | 600 | 100 | 25 |
| 4 | 276,672 | 11,528 | 2,882 |
| 5 | 1,299,395,520 | 10,828,296 | **2,707,074** |

The five-set count is the same in two runs using different reflection handling. In 128 of these diagrams the empty cell is fourth from the nearer end. In every other diagram it is in a corner. The [noncorner example](odd.txt) is drawn in the note.

Bultena, Klimesh and Ruskey's preprint mentions an unfinished count for five sets and lists 34 and 3,034 for the two preceding cases. My counts follow the equivalence stated above. The reason for the difference is unclear. The [six-set note](six/) gives a counterexample to Conjecture 5 of the journal article, along with 23,296 inequivalent examples.

## Reproduce

Use a C++20 compiler, with optimizations. The complete searches each take minutes or longer on a single CPU core. The entries labeled “nodes” are prefix counts by depth, including the empty prefix.

```sh
c++ -std=c++20 -O3 -march=native enumeration.cpp -o enumeration
./enumeration 5
c++ -std=c++20 -O3 -march=native halves.cpp -o halves
./halves
c++ -std=c++20 -O3 -march=native noncorner.cpp -o noncorner
./noncorner
c++ -std=c++20 -O3 -march=native pieces.cpp -o pieces
./pieces
python mini.py
```

* [Full search](all5.txt) grows the arrays one column at a time and divides the final count by four. With no argument it stops at four sets.
* [Second search](half5.txt) fixes the empty cell in the top row of the left half, computes the still-needed bits by a union lookup, and reports counts by column.
* `noncorner.cpp` is the second search restricted to a noncorner empty cell. Its output includes a witness.
* [Direct shape search](pieces.txt) generates connected sets of cells and selects unordered families that split every current region in half. It compares the four orientations explicitly for up to four sets.
* `mini.py` tries all labelings for two and three sets and checks each bit by flood fill.

The code is MIT licensed. The note and illustrations are CC BY 4.0. I used OpenAI Codex to develop and check the search and prepare the note and diagrams.

A [separate construction](../polyvenn-rectangles/) covers rectangular diagrams with the empty set outside for every composite order.
