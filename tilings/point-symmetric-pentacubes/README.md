# Smallest point-symmetric solids made from pentacubes

[Six-page illustrated note](Manas-Agarwal-Point-symmetric-pentacubes.pdf) · [Torsten Sillke’s question](https://www.math.uni-bielefeld.de/~sillke/PROBLEMS/poly-sym) · [George Sicherman’s examples](https://sicherman.net/c5odd/c5iodd.html)

Manas Agarwal with OpenAI Codex

Seven copies of F are enough and no smaller odd number works. Sicherman already shows a seven-piece example. I get 86 minimum tilings of 86 different solids. One is flat. The other 85 have inversion as their only nonidentity symmetry.

I checked all 23 free pentacubes, with two rules for each of the six chiral pieces. The plain label uses one hand throughout. A suffix `m` allows either hand independently on each tile. Inversion has to preserve the union of the occupied cells. It need not preserve the partition into pieces.

* [counts.csv](counts.csv) gives all 29 minima, their tiling and solid counts, how many minimum solids have only inversion, and the largest number of minimum tilings of any one solid.
* [examples.txt](examples.txt) contains all 389 minimum tiling records. Counting across both rules and identifying mirror copies gives 387 different tilings of 359 solids.
* In 18 cases the minimum stays the same if extra symmetries are forbidden. In the other 11 cases the next odd size works. [only.txt](only.txt) gives a witness for each of those 11, and [extra-counts.csv](extra-counts.csv) counts all minimum tilings and solids with only inversion in those cases.
* [pieces.txt](pieces.txt) defines the labels by cells. Page 3 of the note illustrates the nonplanar pieces. The records give a label, the number of pieces, then five integers per piece. Each integer is x + 81y + 81²z with balanced digits from −40 to 40 and origin at the center. The second program uses base 101 internally.

In each row I identify solids by all 48 signed permutations of the coordinates. I identify tilings by the same group when both hands are available or the piece is achiral, and by the 24 rotations for a single hand. Pieces of the same kind are interchangeable.

## Quick checks

Use Python 3.10 or later without optimization in this folder. No packages are required.

```text
python seven.py
python compare.py
```

The first command is a separate short proof by exhaustive search for F through five and a direct test of one example with seven. The second checks the piece catalogues, all the stored tilings and their symmetries. It checks the counts in the witness file but cannot by itself exclude a missing solution.

## Full enumeration

The two searches use different placement generators, cell encodings and branching rules. The first generates all free pentacubes. The second uses the specified pieces and quarter turns. Regenerate the inputs, build the C++20 programs and run from this directory. On Windows use `.exe` for executables and a shell that preserves plain text when redirecting output.

```text
python shapes.py
python rebuild.py
c++ -std=c++20 -O3 -march=native odd.cpp -o odd
c++ -std=c++20 -O3 -march=native second.cpp -o second
./odd 9 > first.txt
./second 9 > second.txt
python extend.py
python extend.py second
python compare.py first.txt second.txt --more
```

The last command compares the complete canonical tiling lists, including the 11 additional counts. The two extension searches treat a symmetric partial union differently. One adds two tiles separately to every stored smaller tiling. The other tries the entire boundary during recursion. The nine-piece searches can take a while. Pages 5 and 6 explain inclusion of the center, early closure and connectivity.

The diagrams and text are CC BY 4.0 and the code is MIT licensed. OpenAI Codex helped design, implement and check the searches and prepare the note and figures.
