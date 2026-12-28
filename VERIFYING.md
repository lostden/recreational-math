# Reproducing a result

Start in the repository root. Use Python 3.10 or newer with assertions enabled. No package installation is needed for these commands. The last command also needs Node.js 18 or newer.

```sh
python verify.py
python verify.py --extended
python verify.py --extended --node
```

The default run checks a small selection. The last command includes that selection, the longer Python checks and the Math Magic JavaScript checks. It takes several minutes on a typical desktop. A nonzero exit means a check failed. The script changes to each program's folder so it can find the corresponding data. You can also run any program directly from its own folder.

## What a passing check means

A **construction** is enough to prove existence. A tiling checker can read every piece and test its shape, placement, contacts and coverage. To show a **minimum** as well, a second argument has to exclude every smaller candidate. Some such arguments are on paper, some use separate exhaustive searches. A **bound** records just the direction that has been proved.

The main runner is a convenient test of the examples and a selection of the proofs. It does not repeat every exhaustive search. Where a note still refers to an attachment with a `.txt` suffix, the corresponding source file here ends in `.py` or `.cs`. The folder names and file names are lower case except for a few C# listings. The two quadratics notes are chronological. Use [the update](numbers/twin-primes/cyf-41-update.pdf) for the latest counts.

## Longer checks

Run the examples below **inside the linked folder**. C# source files carry their own invocation instructions. PowerShell 7.4+ can compile a single listing in memory. For example, from [the chessboard folder](boards/chessboard/), run

```powershell
Add-Type -TypeDefinition (Get-Content -Raw ./four-holes.cs) -CompilerOptions '/optimize'
[FourHoles]::new().Show("a3b3g3h3")
[FourHoles]::new().Check()
```

A C# 12 console application on .NET 8 or newer also works. Add the individual listing to the project and use the indicated call from `Program.cs` in a Release build. Use a fresh working directory for searches that produce files. Some enumerations take hours.

| Topic | How to go further |
| --- | --- |
| [Common figures](tilings/common-figures/) | `python check.py --all --jobs 4` replays all 1,408 exclusions. The two examples in the short run illustrate the two proof methods. |
| [Interplay](puzzles/interplay/) | The default checks all supplied blockers and their combinations. In a separate environment, install `python-sat` with CaDiCaL 1.9.5 support and run `python interplay-checks.py --complete` to prove that the blocker list is complete. |
| [Isolated hexominoes](tilings/isolated-hexominoes/) | `python hexomino-checks.py --minima 14 23` checks one ordered pair. Omit the two numbers for every minimum claim. The default checks constructions and exclusions. |
| [Partridge rectangles](tilings/partridge-rectangles/) | `python check.py` verifies the drawings and case list. Compile both C++17 searches and run `python check.py ./sky ./audit` for the exclusions |
| [Polyiamond pairs](tilings/polyiamond-pairs/) | `python Manas-Agarwal-Polyiamond-checks.txt` checks 890 exclusions and all 110 pieces in three pentagons |
| [Hexomino pairs](tilings/hexomino-pairs/) | `python Manas-Agarwal-Hexomino-checks.txt` checks all 798 entries, including the finite exclusion proofs and 19,377 placements |
| [Isolated pentominoes](tilings/isolated-pentominoes/) | `minimum-rectangles.cs` checks the lower bounds, with `[RectangleCheck]::Prove("TL")` for a single pair. The Python checker handles positive examples and obstructions. |
| [Guide to Hexominoes](tilings/hexomino-guide/) | `nebula-check.cs` tests the narrow cases. `layer-counts.cs` generates the layer results. Use `python hexomino-guide-checks.py pair7.txt triple10.txt` to compare the outlines. |
| [Knight tours](boards/knight-tours/) | `python knight-paths.py --count 12` enumerates quarter-turn circuits for side 12. See `knight-counts.cs` for larger counts. |
| [Essential pieces in Interplay](puzzles/interplay/essential/) | Run `python check.py` and `python statistics_check.py`. The README gives two independent enumerations. |
| [Chessboard](boards/chessboard/) | `four-holes.cs` covers square and domino placements. `python triangle-checks.py --all` prints the stepped dissections. |
| [Tantrix](puzzles/tantrix/) | `loop-bound.cs` and `face-count.cs` give two implementations for the edge bound. The Python program checks the three-loop case. |
| [Math Magic](math-magic/README.txt) | `node verify.cjs` also searches the 31 grid maxima. The main runner supplies `--witnesses` for this part. The separate proof notes explain the bounds. |
| [Equal digit frequencies](numbers/digit-frequencies/) | The Python script tests endpoints and consistency. The C# listings enumerate the root intervals. The two tables separate full counts and ranges. |
| [Mike Keith’s integer conjectures](numbers/keith-conjectures/) | `python audit.py` checks the palindrome logs and shorter searches. The full search uses Clang. `python weights.py` uses python-flint and rebuilds the counts for 900 repdigits. |
| [Affine line arrangements](geometry/affine-line-sweeps/) | Run `python count.py` to verify the example and compute all three integers. The Lean proofs recover the missing partners in the sweep |
| [Non-overlapping words](words/non-overlap/) | Run `python bounds.py` for the exact rational calculations. Five Lean files prove the inequalities and the six bounds |
| [Block determinant bounds](matrices/block-determinants/) | Run `python integers.py` for all 24 arithmetic checks. Thirteen Lean files cover the matrix inequalities and numerical instances |
| [Even determinant bounds](matrices/even-determinants/) | Run `python integers.py` to check all six integer bounds. The eight Lean files prove the general theorem. |
| [Maximal determinants](matrices/determinant-bounds/) | Run `python check.py` for all 12 rows. The six Lean files prove the matrix argument and the resulting integer bounds |
| [Rectangular polyVenn extensions](geometry/polyvenn-rectangles/extensions/) | Run `python verify.py 23` for all 43 files and the four doubled rectangles. Use `--quick` for the building blocks and census |
| [Polyomino Venn diagrams](geometry/polyvenn-rectangles/) | Run `python check.py` for the block conditions, exact labels and one simple boundary per set. The general proof is in the note |
| [Six sets in two rows](geometry/two-row-polyvenns/six/) | Run `python check6.py` to check the counterexample. The optional `moves.cpp` and `recount.py` give and independently check the lower bound |
| [Two-row polyomino Venn diagrams](geometry/two-row-polyvenns/) | Two C++20 searches count the five-set cases. Separate programs enumerate smaller cases by direct shape and labeling searches |
| [Different triangle areas in a fan](geometry/distinct-triangle-areas/) | The proof is on paper. `python check.py` checks arc counts and fans by integer arithmetic |
| [Vertex-centroid moves](geometry/vertex-centroid-moves/) | Run `python steer.py` for exact checks in dimensions 2 through 5 and `python example.py` to certify the ten-move example |
| [Cyclic strip colorings](geometry/cyclic-strip-colorings/) | Run `python stripe.py` for the exact endpoints and `python ellipse.py` for an independent test over all angles for each chosen input |
| [Nested simplices](geometry/nested-simplices/) | The proof is self-contained. `python check.py` checks 121,114 indicator cases and 686 sharp limiting examples using integers |
| [Non-empty strips](geometry/non-empty-strips/) | The proof uses no computer. `python check.py` illustrates the projection gaps and selection counts |
| [Heilbronn triangle problem](geometry/heilbronn/) | Run `python3 angleaudit.py` for 1,141 hull cases. The formal proofs build in the linked Lean project |
| [C(16,6,3) ≥ 37](designs/covering-16-6-3/) | Run the C++20 enumerator, `isolate16.py` and either agreement check in the linked instructions |
| [C(14,6,3) = 25](designs/covering-14-6-3/) | Compile and run `cover1463.cpp` with C++17. The second check runs `tripartite.cpp` and `cliques.py` |
| [Three covering bounds](designs/covering-plane/) | In the linked Leaps in Bounds project, `lake build LeapsInBounds.Proofs.CoveringDesignPlane` compiles the three theorems |
| [Tunneled L-trominoes](tilings/tunneled-trominoes/) | Run `python3 check.py` to check all three routes and both symmetry counts |
| [Six squares with common holes](tilings/tetromino-layers/) | Run `python3 check.py` to build the 54 marked types and check both stacks |
| [Largest irreducible covers](tilings/irreducible-covers/) | Run `python check.py pentominoes.txt`, `python check.py hexiamonds.txt --tri` and `python maxcheck.py pentaedges.txt`. The README gives the three exhaustive searches. |
| [Pentaedge tilings](tilings/pentaedges/) | Run `python check.py` and `python k6.py`. The README gives the full counts in C++20. |
| [One copy of every heptomino](tilings/succinct-heptominoes/) | Run `python witness.py`, `python conditions.py` and `python local.py`. The README gives the C++ enumeration, three restricted minima and the exclusion through 149. |
| [Map folding](tilings/map-folding/) | Run `python check.py` for the arithmetic and example. The README links the pinned Lean proofs and replay instructions. |
| [Pentacubes in 31 symmetry classes](tilings/pentacube-symmetries/) | `python zed.py` checks Z under BC10. `python auditall.py --lists` checks all examples and minimum lists. The directory gives three full replay commands |
| [An odd cake for R](tilings/odd-pentacube-cakes/) | Run `python cakecheck.py` and `python leastcake.py`. A separate SAT calculation is included for all 5,314 smaller candidates |
| [Odd box for A and G](tilings/odd-pentacube-boxes/a-and-g/) | `python check.py` verifies all 585 cells. With `python-sat`, run `python exclude.py` and `python grouped.py` to exclude 5 × 9 × 11 |
| [G and R, both hands](tilings/odd-pentacube-boxes/g-and-r/) | `python check.py` verifies six boxes and two exchanges. With `python-sat`, run `python exclude.py` and `python ordinary.py` for the lower bounds |
| [Odd box for A and R](tilings/odd-pentacube-boxes/) | Run `python checkbox.py` to check the tiling and exclude smaller dimensions, then `python findar.py` to reproduce the placements |
| [Full cubic symmetry](tilings/full-symmetry-pentacubes/) | Run `python repeat.py` for the 23 examples, then compile the enumerators and run `python repeat.py minima` and `python repeat.py others` for the exclusions |
| [Point-symmetric pentacubes](tilings/point-symmetric-pentacubes/) | Run `python seven.py` for F and `python compare.py` for the witnesses. The two C++20 searches and extension counts have separate instructions |
| [Magic Heptominoes](tilings/magic-heptominoes/) | Run `python3 magic7.py` or compile `rectangle.cpp` as C++17 and run it with argument `7` |
| [Consecutive primes in a 9 by 9 square](numbers/consecutive-prime-grid/) | `python small.py` checks the first possible start under the two general tests. Two C++17 checks reproduce the pandiagonal exclusion |
| [Prime islands](numbers/prime-islands/) | `python examples.py` checks all seven diagrams. `python audit.py` checks the local coordinates, boundary factors and count identities. Two C++17 programs reproduce the frequency tables |
| [Prime magic squares](numbers/prime-magic-squares/) | `python archive_check.py` checks the ZIP and square file digests. Unzip a square and run the standalone C++17 verifier on the `.msq` file for a full check of the entries and line sums. The faster verifier uses primesieve. |
| [World of Numbers](numbers/world-of-numbers/) | `python nine-verification.py` checks all 362,880 multipliers and both extremes. Rebuild with `nine-check.cs` followed by `python nine-verification.py --build regular.csv` to recompute the minima. Use `python palindrome-checks.py --rank 20` for the longer rank computation. |

The proof in each PDF or Markdown note supplies the reasoning that connects these outputs to the question. Where a claim involves infinitely many cases, finite example checks serve as illustrations of that argument.
