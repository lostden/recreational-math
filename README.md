[![Recreational Mathematics by Manas Agarwal. A construction of 63 G pentacubes with twelve symmetries.](assets/cover.png)](solids/pentacubes/)

# Recreational Mathematics

**[Manas Agarwal](https://github.com/lostden)** · Primary contributor and maintainer · [ORCID](https://orcid.org/0009-0008-1841-3619)<br>
**[OpenAI Codex](https://github.com/codex)** · AI co-contributor

Can 63 identical pieces make a solid with twelve symmetries if you can rotate the pieces but never turn one into its mirror image? The picture above is one answer. The five cubes of each G have the same colour. If you want to take it apart, [the coordinates](solids/pentacubes/symmetry-coordinates.csv) tell you exactly where every piece goes.

I collect problems where a drawing, a short argument or a finite search can settle a question. I used OpenAI Codex to find constructions, develop proofs, write programs and run checks. Some notes give an exact answer. Others give a better example or a bound and explain what remains open.

[Published contributions](#published-contributions) · [Browse the results](#results) · [Run the checks](VERIFYING.md) · [Credits and citation](CREDITS.md) · [Download the collection](https://github.com/lostden/recreational-math/archive/refs/heads/main.zip)

## Published contributions

*The Open Problems Project* cites two of my geometry preprints and their verification code. For [Problem 58](https://topp.openproblem.net/p58), I found an exact test for a family of strip colorings. The general three-color question remains open. For [Problem 60](https://topp.openproblem.net/p60), Yongjie Guan proved reachability. I improved the move bound for nearby targets from $3dn$ to $dn+d$.

[Leaps in Bounds](https://leapsinbounds.org/contributors/lostden/) credits me with **168 new bounds**. These include 59 Ramsey bounds, 55 for the Heilbronn triangle problem, 42 for sign matrices, six for binary codes, three for covering designs and three for line arrangements.

The same page lists **75 more bounds** separately. Those are 74 [map-folding estimates](tilings/map-folding/) and one of the [60 Ramsey bounds](numbers/ramsey/), for R(10,13). Of the 243 certificates, 207 were verified by the project and 36 are attested. The site also cites [two notes](designs/covering-14-6-3/) for four [covering-design lower bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/1006).

If three or more lines cross at the same point, how little can you write down and still reconstruct which lines met? [This example with four lines](geometry/affine-line-sweeps/Manas-Agarwal-Affine-line-sweeps.pdf) illustrates the proof behind [three accepted upper bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/989).

How many binary words can you pick if no nonempty proper prefix of a word may be a suffix of any word in the set, including itself? At [length 35](https://leapsinbounds.org/constants/binary-nonoverlapping-code-35/), the upper bound fell from 306,044,776 to 291,408,279. The [four-page proof](words/non-overlap/) covers all six lengths from 30 through 35.

At [order 23](https://leapsinbounds.org/constants/hadamard-maxdet-23/), the biggest determinant of a matrix of 1s and −1s is at most 2,981,315,347,480,576 by [this argument](matrices/block-determinants/). Leaps in Bounds [accepted 24 bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/983) from the proof. [Ali Uyar](https://doi.org/10.5281/zenodo.25122096) reports a stronger result. I used his first two lemmas in the proof.

At [order 106](https://leapsinbounds.org/constants/hadamard-maxdet-106/), the usual upper bound for sign matrices is 210 × 104⁵². I got it down to √44096 × 104⁵². The [same estimate](matrices/even-determinants/) works for a whole class of even orders. [Six bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/978) were added to the table.

Fill a 65 by 65 matrix with 1s and −1s. The [new upper bound on its absolute determinant](https://leapsinbounds.org/constants/hadamard-maxdet-65/) is about 0.58% smaller. The [same argument](matrices/determinant-bounds/) works for 11 other sizes. [All 12 proofs](https://github.com/daniel-munro/leaps-in-bounds/pull/975) use both the row and the column inner products.

For the Heilbronn triangle problem, one [estimate for an integral](geometry/heilbronn/) gives 28 tighter upper bounds for [points in a triangle](https://leapsinbounds.org/families/heilbronn-triangle/) and 27 for [points in a square](https://leapsinbounds.org/families/heilbronn-square/). The [55 accepted proofs](https://github.com/daniel-munro/leaps-in-bounds/pull/973) leave the exact values open.

The three lower bounds for covering designs are [40 for C(14,5,3)](https://leapsinbounds.org/constants/covering-design-14-5-3/), [100 for C(15,6,4)](https://leapsinbounds.org/constants/covering-design-15-6-4/) and [229 for C(16,7,5)](https://leapsinbounds.org/constants/covering-design-16-7-5/). [Read the two-page proof](designs/covering-plane/Manas-Agarwal-Covering-plane.pdf) or [see the accepted Lean proofs](https://github.com/daniel-munro/leaps-in-bounds/pull/971).

George Sicherman credits my [two minimum pentomino rectangles and 56 impossibility proofs](https://sicherman.net/n5rectpairsep/index.html). He also lists six exclusions involving isolated trominoes on [rectangles](https://sicherman.net/n3iso-6rect2/index.html) and [L-shaped boards](https://sicherman.net/n3iso6l/index.html). [Explore the two tilings and their checks](tilings/isolated-pentominoes/).

In his [December 2026 update to *The Prime Queen Attacking Problem*](https://www.cadaeic.net/primeq.htm#:~:text=2026%20December%20Update), Mike Keith published four of my diagrams. On the 11 × 11 board the queen attacks **29** primes. On the 12 × 12 board it attacks **32**. Both scores reach the upper bound. [See all four boards and check the moves](boards/prime-queen/).

These 45 pages credit or mention the work. I count each page once, even when it lists several results. The total includes a diary entry and a news announcement.

| Editor | Pages |
| --- | --- |
| Carlos Rivera · Prime Puzzles | [Puzzle 1294 · Prime magic squares](https://www.primepuzzles.net/puzzles/puzz_1294.htm). Rivera posted my construction, note and checker. He says he hasn’t verified my claims. |
| The Open Problems Project | [58 · Monochromatic triangles](https://topp.openproblem.net/p58) · [60 · Vertex-centroid moves](https://topp.openproblem.net/p60) |
| Patrick De Geest · World of Numbers | [70](https://www.worldofnumbers.com/won70.htm) · [96](https://www.worldofnumbers.com/won96.htm) · [218](https://www.worldofnumbers.com/won218.htm) · [223](https://www.worldofnumbers.com/won223.htm) · [229](https://www.worldofnumbers.com/won229.htm) |
| George Jelliss · Jeepyjay Diary | [Knight paths and a dissection, mentioned in “Second AI Email”](https://jeepyjay.blogspot.com/2026/12/second-ai-email.html) |
| George Sicherman · Odd boxes and cakes | [Four pentacube pairs](https://sicherman.net/c5box2/c5oddbox2.html) · [Mike Reid’s R box](https://sicherman.net/c5box/c5oddbox.html) · [R cake](https://sicherman.net/c5cake/index.html) |
| Jaap Scherphuis · Tantrix | [Five ways to reach the maximum of 25 in the three-loop puzzle](https://www.jaapsch.net/puzzles/tantrix.htm) · [Enumeration](puzzles/tantrix/) |
| Andrew Bayly · Isolated hexominoes | [Isolated hexomino pair rectangles](https://andrewbayly.github.io/2025/05/08/isolated-hexomino-pair-rectangles.html) · [Placements and checks](tilings/isolated-hexominoes/) |
| Shyam Sunder Gupta · Can You Find | [39, prime sums](https://shyamsundergupta.net/canyoufind.htm#cyf39) and [41, twin primes](https://shyamsundergupta.net/canyoufind.htm#cyf41) share a page. Gupta also mentions both in his [31 December 2026 announcement](https://shyamsundergupta.net/whatisnew.htm). |
| George Sicherman · Other hexomino pair tables | [L shapes](https://sicherman.net/n6l2/index.html) · [Rectangles](https://sicherman.net/n6rect2/index.html) · [Single-cell holes](https://sicherman.net/n6rect2holes/index.html) · [Domino holes](https://sicherman.net/n6rect2domholes/index.html) · [Either kind of hole](https://sicherman.net/n6rect2monodomholes/index.html) · [Scale 2](https://sicherman.net/n6scale2pair/index.html) |
| George Sicherman · Hexomino pairs with missing corners | [One corner](https://sicherman.net/n6cor1pair/index.html) · [Two adjacent corners](https://sicherman.net/n6cor2apair/index.html) · [Two opposite corners](https://sicherman.net/n6cor2opair/index.html) · [Three corners](https://sicherman.net/n6cor3pair/index.html) · [Four corners](https://sicherman.net/n6cor4pair/index.html) |
| George Sicherman · Heptiamonds | [Pairs tiling pentagons](https://sicherman.net/m7pent2/index.html) |
| Mike Keith · Cadaeic.net | [The Prime Queen Attacking Problem](https://www.cadaeic.net/primeq.htm) |
| Erich Friedman · Math Magic | [Digit grids](https://erich-friedman.github.io/mathmagic/0603.html) · [Cube dissections](https://erich-friedman.github.io/mathmagic/0714.html) · [Power grids](https://erich-friedman.github.io/mathmagic/0611.html) · [Square tilings](https://erich-friedman.github.io/mathmagic/0520.html) |
| George Sicherman · Mixed solids | [Q and X](https://sicherman.net/c45odd2/) · [G and X](https://sicherman.net/c5odd2/) |
| George Sicherman · Planar tilings | [Isolated pentomino pairs](https://sicherman.net/n5rectpairsep/index.html) · [Trominoes in rectangles](https://sicherman.net/n3iso-6rect2/index.html) · [Trominoes in L shapes](https://sicherman.net/n3iso6l/index.html) |
| George Sicherman · G pentacubes | [CF6](https://sicherman.net/c5odd/c5cf6odd.html) · [H12](https://sicherman.net/c5odd/c5h12odd.html) · [BBC2](https://sicherman.net/c5odd/c5kodd.html) · [AE8](https://sicherman.net/c5odd/c5ae8odd.html) · [BFF8](https://sicherman.net/c5odd/c5bff8odd.html) · [EF6](https://sicherman.net/c5odd/c5fodd.html) · [EEE6](https://sicherman.net/c5odd/c5eee6odd.html) |

The seven symmetry listings come from [two 63-piece solids](solids/pentacubes/). [Credits and sources](CREDITS.md#published-contributions) describe what each editor included.

## Try a result

With Python 3.10 or newer, run these commands from the repository root. No packages are needed.

```sh
python solids/pentacubes/symmetry-checks.py
python boards/prime-queen/prime-queen-checks.py 11 11
python verify.py
```

The first command checks the pieces and counts the symmetries. The second prints an 11 × 11 knight's tour on which one queen attacks **29 primes**, matching the upper bound. The third runs a short selection across the collection. [Verification notes](VERIFYING.md) explain which longer searches establish optimality and how to repeat them.

## Results

### Solids, tilings and colourings

| Read the argument | What it establishes | Files |
| --- | --- | --- |
| [G pentacubes](solids/pentacubes/two-g-oddities.pdf) and [mixed solids](solids/pentacubes/pair-oddities-and-tilings.pdf) | Two 63-piece solids with 12 and 16 symmetries, fully symmetric mixed solids, and separate planar tiling exclusions | [Six constructions](solids/pentacubes/) |
| [Common figures](tilings/common-figures/) | For 1,408 pairs of tiles, no nonempty finite figure admits both tilings | [Cases](tilings/common-figures/pairs.csv) |
| [The cross and the bar](tilings/cross-and-bar/cross-and-bar.pdf) | A rectangle obstruction, a finite-width strip theorem and a counterexample in the half-plane for bars of length at least four | [Check](tilings/cross-and-bar/) |
| [Partridge numbers of rectangles](tilings/partridge-rectangles/Manas-Agarwal-Partridge-rectangles.pdf) | Independent verification of the six known ratios below order eight, with the related parallelogram argument | [Two searches and eight packings](tilings/partridge-rectangles/) |
| [Polyiamond pairs](tilings/polyiamond-pairs/Manas-Agarwal-Polyiamond-pairs.pdf) | All 40 open pentiamond and heptiamond triangle pairs, 850 other exclusions and three pentagons | [Proof checks and drawings](tilings/polyiamond-pairs/) |
| [Hexomino pairs](tilings/hexomino-pairs/Manas-Agarwal-Hexomino-pairs.pdf) | 798 entries across eleven tables. 706 impossibilities, 86 question marks tiled and six improvements | [Proof checks and drawings](tilings/hexomino-pairs/) |
| [Isolated pentominoes](tilings/isolated-pentominoes/isolated-pentomino-rectangles.pdf) | 75 minima and 56 exclusions. V with isolated W remains open | [Placements and code](tilings/isolated-pentominoes/) |
| [Isolated hexominoes](tilings/isolated-hexominoes/hexomino-pairs.pdf) | 240 exclusions, 49 proven minima and four further upper bounds | [Cases and code](tilings/isolated-hexominoes/) |
| [Guide to Hexominoes](tilings/hexomino-guide/hexomino-guide.pdf) | A 20 × 21 Nebula rectangle, layer counts, strip results and several bounds | [Checks](tilings/hexomino-guide/) |
| [Pentomino superforms](tilings/superforms/pentominoes.pdf) | Colourings, perimeter and open-piece minima. The four-colour minimum is unresolved | [Check](tilings/superforms/) |
| [Strict tetromino colourings](tilings/tetrominoes/strict-tetrominoes.pdf) | Sixfold I, L, S and T replicas | [Check](tilings/tetrominoes/) |

### Boards and mechanical puzzles

| Read the argument | What it establishes | Files |
| --- | --- | --- |
| [Prime queen](boards/prime-queen/prime-queen.pdf) | Maxima of 29 on 11 × 11 and 32 on 12 × 12. The checker includes 572 tours | [Diagrams](boards/prime-queen/prime-queen-diagrams.pdf) · [Scores and code](boards/prime-queen/) |
| [Non-intersecting knight tours](boards/knight-tours/knight-tours.pdf) | Quarter-turn questions for sides 12, 14 and 21 | [Paths and counts](boards/knight-tours/) |
| [Chessboard dissections](boards/chessboard/chessboard-dissections.pdf) | Stepped cuts, four missing cells and two-domino placements | [Checks](boards/chessboard/) |
| [Peg solitaire](boards/peg-solitaire/nine-by-nine.pdf) | A 32-jump loop ending at a5, an exclusion of 33 and a 31-move central game of unknown optimality | [Moves and check](boards/peg-solitaire/) |
| [Interplay](puzzles/interplay/interplay.pdf) and [essential pieces](puzzles/interplay/essential/Manas-Agarwal-Interplay.pdf) | The minimum is 34 pieces. There are 802 full lockouts where every piece is needed. | [Original check](puzzles/interplay/) · [All positions and checks](puzzles/interplay/essential/) |
| [Gent's Game](puzzles/dominoes/dominoes.pdf) | Extremes for unique pairs and repeated dominoes. The minimum frequency product remains open | [Check](puzzles/dominoes/) |
| [Vee-21 colours](puzzles/vee-21/vee-21.pdf) and [locks](puzzles/vee-21/locked-vees.pdf) | Eight classes of three-colour arrangements and two locks under a rigid planar model | [Checks](puzzles/vee-21/) |
| [Tantrix](puzzles/tantrix/loop-scores.pdf) | Loop maxima of 136 and 25. See [independent work on 136](https://github.com/renidrag/tantrix-136-proof) | [Checks](puzzles/tantrix/) |
| [Disko](puzzles/disko/) | An exact 44-contact packing under explicit assumptions about the disc sizes | [Certificate](puzzles/disko/check.py) |

### Numbers, grids and dissections

| Read the argument | What it establishes | Files |
| --- | --- | --- |
| [Math Magic](math-magic/math-magic.pdf) · [Illustrated introduction](math-magic/small-math-problems.pdf) | A side-133 cube counterexample, digit grids, power grids and square tilings. The all-sevens and 4–7 existence questions remain open | [Proofs and data](math-magic/) |
| [Palindromic multiples](numbers/world-of-numbers/palindromic-multiples.pdf) and [number patterns](numbers/world-of-numbers/number-patterns.pdf) | Five World of Numbers problems, including 362,880 multiplier witnesses | [Tables and checks](numbers/world-of-numbers/) |
| [Quadratics and twin primes](numbers/twin-primes/cyf-41.pdf) · [Updated counts](numbers/twin-primes/cyf-41-update.pdf) | Explicit examples, including 12,837 distinct twin pairs in 100,000 inputs. These are lower bounds | [Trial division](numbers/twin-primes/) |
| [Prime sums from ten primes](numbers/prime-subset-sums/cyf-39.pdf) | The maximum is 422 distinct prime sums, or 412 if singletons are excluded. The best explicit example here gives 284 or 274 | [Proof and checks](numbers/prime-subset-sums/) |
| [Two searches for Mike Keith’s integer conjectures](numbers/keith-conjectures/integer-conjectures.pdf) | Repdigit polygonal numbers through 100 digits and four-base palindromes below 10⁵⁰. Both searches give finite bounds | [Programs, counts and logs](numbers/keith-conjectures/) |
| [Which line did it cross?](geometry/affine-line-sweeps/Manas-Agarwal-Affine-line-sweeps.pdf) | Three upper bounds for arrangements of 10, 11 and 12 lines, including parallel and concurrent lines | [Lean proofs and arithmetic](geometry/affine-line-sweeps/) |
| [Non-overlapping binary words](words/non-overlap/Manas-Agarwal-Non-overlapping-words.pdf) | Six upper bounds for lengths 30 to 35, saving 14,636,497 words at length 35 | [Proofs and arithmetic](words/non-overlap/) |
| [A gap below the block maximum](matrices/block-determinants/Manas-Agarwal-Block-determinants.pdf) | Proofs for 24 sign matrix orders congruent to 3 modulo 4, with the first case at order 23 | [Lean proofs and arithmetic](matrices/block-determinants/) |
| [Even orders and the Ehlich–Wojtas bound](matrices/even-determinants/Manas-Agarwal-Even-determinants.pdf) | A uniform gap for orders congruent to 2 modulo 4 with 2n − 2 outside the sums of two squares, starting at 34 | [Six examples and Lean proofs](matrices/even-determinants/) |
| [Maximal determinants](matrices/determinant-bounds/Manas-Agarwal-Determinant-bounds.pdf) | Twelve upper bounds for sign matrices, from order 65 to 117, by estimating the error in the two Gram matrices | [Lean proofs and integers](matrices/determinant-bounds/) |
| [Rectangular polyVenns through 23 sets](geometry/polyvenn-rectangles/extensions/Manas-Agarwal-PolyVenn-families.pdf) | All 86 dimension pairs, 145 widths with arbitrary multiples of their periods and two further infinite families | [Diagrams and boundary checks](geometry/polyvenn-rectangles/extensions/) |
| [Rectangular polyomino Venn diagrams](geometry/polyvenn-rectangles/Manas-Agarwal-PolyVenn-rectangles.pdf) | Two infinite families with the empty set outside. Every composite number of sets is covered, including all odd composite orders | [Generator and checks](geometry/polyvenn-rectangles/) |
| [A six-set polyVenn in two rows](geometry/two-row-polyvenns/six/Manas-Agarwal-Six-set-PolyVenn.pdf) | Counterexample to Conjecture 5 of Bultena, Klimesh and Ruskey. At least 23,296 inequivalent diagrams, including 8,448 with six trees | [Matrix and verifiers](geometry/two-row-polyvenns/six/) |
| [Two-row polyomino Venn diagrams](geometry/two-row-polyvenns/Manas-Agarwal-Two-row-PolyVenns.pdf) | 2,707,074 five-set diagrams up to renaming and reflection. Only 128 have an empty cell away from a corner | [Counts and checks](geometry/two-row-polyvenns/) |
| [Different triangle areas in a fan](geometry/distinct-triangle-areas/Manas-Agarwal-Distinct-triangle-areas.pdf) | A linear lower bound for Eddie Grove’s question. At least ⌈n/3⌉ distinct areas in a fan for every strictly convex n-gon with n ≥ 5 | [Proof and examples](geometry/distinct-triangle-areas/) |
| [How many vertex-centroid moves are enough?](geometry/vertex-centroid-moves/Manas-Agarwal-Vertex-centroid-moves.pdf) | A local bound of dn + d, a path-following algorithm and two sharp exponents for small moves | [Exact checks](geometry/vertex-centroid-moves/) |
| [How narrow should the strips be?](geometry/cyclic-strip-colorings/Manas-Agarwal-Cyclic-strip-colorings.pdf) | Graham’s triangle problem. An exact strip criterion for nonobtuse triangles and a six-color bound of 0.05862 for the shortest side | [Proof and checks](geometry/cyclic-strip-colorings/) |
| [Nested simplices](geometry/nested-simplices/Manas-Agarwal-Nested-simplices.pdf) | Volume refinement of Macalester Problem 834. Sharp edge sums in all dimensions and the factor (4 − t)/3 for faces of codimension two | [Proof and examples](geometry/nested-simplices/) |
| [Non-empty strips](geometry/non-empty-strips/Manas-Agarwal-Non-empty-strips.pdf) | Valtr’s DIMACS question. Four points near each of at least N⁴ / 9,608 chord lines, or two points at half the distance on at least N⁴ / 2,404 lines | [Proof and examples](geometry/non-empty-strips/) |
| [Heilbronn triangle problem](geometry/heilbronn/Manas-Agarwal-Heilbronn-bounds.pdf) | One rational integral bound improves 55 verified upper bounds for triangles and squares | [Lean proofs and arithmetic check](geometry/heilbronn/) |
| [Covering triples on 16 points](designs/covering-16-6-3/Manas-Agarwal-Covering-16-6-3.pdf) | Two enumerations rule out 36 blocks of size six, leaving 37 or 38 | [Proof programs](designs/covering-16-6-3/) |
| [The covering number C(14,6,3)](designs/covering-14-6-3/Manas-Agarwal-Covering-14-6-3.pdf) | A computer-assisted proof of 25 and two further lower bounds of 54 and 108 | [Two checks](designs/covering-14-6-3/) |
| [Covering triples on 14 points](designs/covering-plane/Manas-Agarwal-Covering-plane.pdf) | A projective plane and a divisibility argument give lower bounds of 40, 100 and 229 | [Lean proofs and checks](designs/covering-plane/) |
| [Tunneled L-trominoes](tilings/tunneled-trominoes/Manas-Agarwal-Tunneled-trominoes.pdf) | An open path and a circuit through 48, and the one hidden end forced for 49 | [Layer drawings and checks](tilings/tunneled-trominoes/) |
| [Six squares with common holes](tilings/tetromino-layers/Manas-Agarwal-Tetromino-layers.pdf) | Two stacks using all 54 decorated tetrominoes once, with 18 holes through every layer | [Drawings and check](tilings/tetromino-layers/) |
| [Largest irreducible covers](tilings/irreducible-covers/Manas-Agarwal-Maximal-covers.pdf) | Exact maxima of 32 squares, 22 triangles and 26 edges, with all 137 largest covers | [Lists and proofs](tilings/irreducible-covers/) |
| [Pentaedge tilings](tilings/pentaedges/Manas-Agarwal-Pentaedges.pdf) | Three puzzles on solids, exact counts and a unique grouping for the two drawings of K₆ | [Tilings and counts](tilings/pentaedges/) |
| [One copy of every heptomino](tilings/succinct-heptominoes/Manas-Agarwal-Heptominoes.pdf) | 150 to 164 squares for all 108 types, with three exact restricted minima | [Placements and checks](tilings/succinct-heptominoes/) |
| [Map folding](tilings/map-folding/Manas-Agarwal-Map-folding.pdf) | Divisibility by twice or four times the area, with 36 improved upper bounds | [Calculations and Lean proofs](tilings/map-folding/) |
| [Pentacubes in 31 symmetry classes](tilings/pentacube-symmetries/Manas-Agarwal-Pentacube-symmetries.pdf) | 469 minima through nine pieces, 430 exclusions through nine and a census of 13,341 tilings for mirrors and half-turns | [Tables and searches](tilings/pentacube-symmetries/) |
| [An odd cake with 45 R pentacubes](tilings/odd-pentacube-cakes/Manas-Agarwal-R-odd-cake.pdf) | Five layers with the four corners removed. Two computations establish the minimum of 45, down from the listed 651 | [Coordinates and checks](tilings/odd-pentacube-cakes/) |
| [The smallest odd box for A and G](tilings/odd-pentacube-boxes/a-and-g/Manas-Agarwal-A-G-odd-box.pdf) | 117 pieces in a 5 × 9 × 13 box. Parity leaves one smaller candidate, excluded twice | [Coordinates and checks](tilings/odd-pentacube-boxes/a-and-g/) |
| [G and R, both hands](tilings/odd-pentacube-boxes/g-and-r/Manas-Agarwal-G-R-odd-boxes.pdf) | Odd boxes of 77 and 81 pieces, both minimal. Includes a drawing for Mike Reid’s 133-piece size and two local exchanges | [Coordinates and exclusions](tilings/odd-pentacube-boxes/g-and-r/) |
| [The smallest odd box for A and R](tilings/odd-pentacube-boxes/Manas-Agarwal-A-R-odd-box.pdf) | A 5 × 5 × 9 box, 18 A pieces and 27 R pieces. A parity count proves that 45 is optimal | [Search and coordinates](tilings/odd-pentacube-boxes/) |
| [Full cubic symmetry for pentacubes](tilings/full-symmetry-pentacubes/Manas-Agarwal-Full-symmetry-pentacubes.pdf) | Known examples proved minimal in 23 cases, plus six lower bounds. The outline has all 48 cube symmetries | [Search and coordinates](tilings/full-symmetry-pentacubes/) |
| [Point-symmetric pentacubes](tilings/point-symmetric-pentacubes/Manas-Agarwal-Point-symmetric-pentacubes.pdf) | Seven F pentacubes are best, with 86 solids. Minimum tiling counts for 29 cases, including a second test excluding extra symmetries | [Lists and searches](tilings/point-symmetric-pentacubes/) |
| [Magic Heptominoes](tilings/magic-heptominoes/Manas-Agarwal-Magic-heptominoes.pdf) | A 33rd nonstraight magic shape, four short impossibilities and a census of all 108 shapes | [Drawings and checks](tilings/magic-heptominoes/) |
| [Consecutive primes in a 9 by 9 square](numbers/consecutive-prime-grid/prime-grid.pdf) | Problem 72. A necessary condition for both versions and no pandiagonal solution with largest prime at most 10¹² | [Two searches](numbers/consecutive-prime-grid/) |
| [Prime islands](numbers/prime-islands/prime-islands.pdf) | Keith’s Problem 74. The first island of size 12 and three more of size 13 starting at 1, examples of sizes 14 and 16 for other starts and counts through order 21 | [Programs and tables](numbers/prime-islands/) |
| [Prime magic squares](numbers/prime-magic-squares/prime-squares-1.pdf) | Seven squares for Carlos Rivera’s Puzzle 1294, of orders 22,359 through 635,526. Each square includes both diagonals | [Downloads and verification](numbers/prime-magic-squares/) |
| [Odd-digit triangular numbers](numbers/odd-triangular/) | Six examples in which both the index and the triangular number use exactly the five odd digits | [Check](numbers/odd-triangular/check.py) |
| [Equal digit frequencies](numbers/digit-frequencies/) | 36 complete counts in powers and two explicitly restricted ranges | [Counts](numbers/digit-frequencies/counts.csv) |

## Where the questions came from

* **Solids and tilings** — [George Sicherman](https://sicherman.net/c5odd/c5cf6odd.html), [Giovanni Resta](https://www.iread.it/Poly/index_it.php), [Torsten Sillke](https://www.math.uni-bielefeld.de/~sillke/PROBLEMS/problem_x_i), [Andrew Bayly](https://andrewbayly.github.io/2025/05/08/isolated-hexomino-pair-rectangles.html), [Michael Keller](https://www.solitairelaboratory.com/hexomino/Hexomino.html), [Alexandre Muñiz](https://puzzlezapper.com/blog/2023/02/cell-colorings/) and [Peter Esser](https://www.polyforms.eu/bfcoloring/tetrominoes.html).
* **Boards and puzzles** — [Mike Keith](https://www.cadaeic.net/primeq.htm), [Mayhematics](https://www.mayhematics.com/t/2nq.htm), [George Bell](https://www.gibell.net/pegsolitaire/9x9/9x9index.html), [Gent's Game](https://www.solitairelaboratory.com/puzzlelaboratory/DominoGG.html), [Gamepuzzles](https://gamepuzzles.com/3color.htm), [Jaap Scherphuis](https://www.jaapsch.net/puzzles/tantrix.htm) and [The Puzzle Museum](https://www.puzzlemuseum.com/month/picm13/2013-11-disko.htm).
* **Numbers and grids** — [Erich Friedman's Math Magic](https://erich-friedman.github.io/mathmagic/0603.html), [World of Numbers](https://worldofnumbers.com/samedigits.htm), [Shyam Sunder Gupta](https://shyamsundergupta.net/canyoufind.htm), [Mike Keith](https://www.cadaeic.net/conjectures.htm) and [Carlos Rivera’s Prime Puzzles](https://www.primepuzzles.net/puzzles/puzz_1294.htm).

## Credit and reuse

Please cite **Manas Agarwal, with OpenAI Codex**, and link the result you used. [CREDITS.md](CREDITS.md) gives attribution details and links to public listings. Code uses the [MIT License](LICENSE). Original notes, figures and data use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

If you find a smaller construction or a mistake, please [open an issue](https://github.com/lostden/recreational-math/issues) with the problem, the specific claim and a way to reproduce it.
