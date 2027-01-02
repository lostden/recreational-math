# Contributors and reuse

**[Manas Agarwal](https://github.com/lostden)** ([ORCID iD 0009-0008-1841-3619](https://orcid.org/0009-0008-1841-3619)) is the primary contributor and maintainer. I directed the project, set the criteria for submissions and verification, and organized the public collection.

**[OpenAI Codex](https://github.com/codex)** is the AI co-contributor. I used Codex to search for constructions, develop arguments, write and run programs, prepare diagrams and draft the mathematical notes. The individual papers describe its role in more detail. I am responsible for maintaining the collection and correcting mistakes.

## How to cite a result

> Manas Agarwal, with OpenAI Codex. *Recreational Mathematics*, 2026. https://github.com/lostden/recreational-math

Please add the specific note, figure, table row or file and the commit you used. For a reused image, a suitable credit is “Manas Agarwal, with OpenAI Codex, Recreational Mathematics, CC BY 4.0” with links to the image and licence. Identify your changes where applicable.

## Licences

* Software, including verification and rendering programs, is released under the [MIT License](LICENSE).
* Original mathematical exposition, diagrams, renderings, tables and proof certificates are available under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) to the extent rights apply. Give appropriate credit, link to the licence and indicate any changes.
* The grants cover only material we can license. Puzzle names, third-party work, original problem statements and other contributors' pre-existing results remain with their respective owners. The underlying mathematical facts can be used freely.

## Published contributions

### The Open Problems Project · Computational geometry

The project, edited by Erik D. Demaine, Joseph S. B. Mitchell and Joseph O’Rourke, cites two December 2026 preprints by Manas Agarwal. OpenAI Codex was my AI co-contributor on the arguments, code, checks and writing. Both entry histories list me among the contributors to the 31 December revisions.

* [58 · Monochromatic triangles](https://topp.openproblem.net/p58) cites [How narrow should the strips be?](geometry/cyclic-strip-colorings/). I give a test for cyclic strips of equal width. Combining narrower strips with the hexagonal coloring of Oswin Aichholzer and Daniel Perz gives six colors whenever the shortest side is at least 0.05862 times the longest. Ron Graham’s general three-color question remains open. [Editorial review and merge](https://github.com/edemaine/topp/pull/110)
* [60 · Transforming polygons via vertex-centroid moves](https://topp.openproblem.net/p60) cites [How many vertex-centroid moves are enough?](geometry/vertex-centroid-moves/). Yongjie Guan solved the reachability problem. For the arithmetic centroid, I improved the upper bound from $3dn$ to $dn+d$ positive moves for sufficiently close targets, where $n$ is the number of points and $d$ is the dimension. The entry also cites my explicit radius and bound for following a path. [Editorial review and merge](https://github.com/edemaine/topp/pull/111)

Erik Demaine reports running both pairs of verification scripts and using GPT-6.3 Astra for a separate audit in the [review of 58](https://github.com/edemaine/topp/pull/110#pullrequestreview-6578710011) and the [review of 60](https://github.com/edemaine/topp/pull/111#pullrequestreview-6580864978). These are editorial checks for the project. Both papers remain preprints.

### Carlos Rivera · The Prime Puzzles and Problems Connection

On [Puzzle 1294](https://www.primepuzzles.net/puzzles/puzz_1294.htm), Carlos Rivera posted my submission for five prime magic squares, credited Manas Agarwal and included my OpenAI Codex disclosure. He links to the [note](https://www.primepuzzles.net/puzzles/Pu%201294%20MA.pdf), [checker](https://www.primepuzzles.net/puzzles/Pu1294%20MA.txt) and [square files](numbers/prime-magic-squares/). Rivera says he hasn’t verified the claims.

### Leaps in Bounds · Ramsey numbers, map folding and covering designs

The [contributor record](https://leapsinbounds.org/contributors/lostden/) distinguishes 168 new bounds from 75 entries for constants with no bound in the registry’s literature. Each entry links to its certificate. Manas Agarwal submitted the results with OpenAI Codex as AI co-contributor.

- [60 Ramsey upper bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/995) build on calderaprime’s four-vertex calculation. The main count includes 53 three-color and six two-color entries, including [R(10,15)](https://leapsinbounds.org/constants/ramsey-10-15/). The site lists [R(10,13)](https://leapsinbounds.org/constants/ramsey-10-13/) separately. These improved the registry’s certified values at submission. Some literature inputs give stronger estimates.
- [38 verified lower bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/996) use the known 3 × 6 count and Tessera868’s boundary-band inequalities. The [36 upper bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/981) are attested. All 74 fall in the separate section.
- The site [cites two notes for four bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/1006). They give [C(14,6,3) ≥ 25](https://leapsinbounds.org/constants/covering-design-14-6-3/), [C(16,6,3) ≥ 37](https://leapsinbounds.org/constants/covering-design-16-6-3/), [C(15,7,4) ≥ 54](https://leapsinbounds.org/constants/covering-design-15-7-4/) and [C(16,8,5) ≥ 108](https://leapsinbounds.org/constants/covering-design-16-8-5/). The previously known construction with 25 blocks makes the first value exact. The four are source citations, separate from the certificate totals.

### Patrick De Geest · World of Numbers

Five plates credit Manas Agarwal and acknowledge OpenAI Codex. [70](https://www.worldofnumbers.com/won70.htm) concerns equal digit frequencies. [96](https://www.worldofnumbers.com/won96.htm) gives the extremal multipliers for all 362,880 arrangements of 1 through 9. [218](https://www.worldofnumbers.com/won218.htm) addresses Xinyao Chen’s question on strings of 5s followed by 6. [223](https://www.worldofnumbers.com/won223.htm) proves four conjectured answers by Chen. [229](https://www.worldofnumbers.com/won229.htm) explains the constants behind Tony Sand’s patterns.

### George Jelliss · Jeepyjay Diary

In [Second AI Email](https://jeepyjay.blogspot.com/2026/12/second-ai-email.html), George Jelliss mentions the non-intersecting knight paths and a stepped chessboard dissection. The signed text acknowledges OpenAI Codex. This is a diary mention. The diagrams are in the project files.

### Andrew Bayly · Isolated hexominoes

[Andrew Bayly](https://andrewbayly.github.io/2025/05/08/isolated-hexomino-pair-rectangles.html) credits George Sicherman and Manas Agarwal, with help from OpenAI Codex for my contribution. In this puzzle, copies of the second hexomino must stay apart. Switching the two pieces changes the problem. [Drawings, case list and checks](tilings/isolated-hexominoes/)

### Shyam Sunder Gupta · Can You Find

Gupta credits Manas Agarwal with OpenAI Codex for two problems on one page. For [39](https://shyamsundergupta.net/canyoufind.htm#cyf39), the maximum number of distinct prime sums from ten primes is 422, or 412 if a sum needs at least two terms. The example on his page gives 279 or 269. A [later example](numbers/prime-subset-sums/) gives 284 or 274.

For [41](https://shyamsundergupta.net/canyoufind.htm#cyf41), Gupta lists six [quadratic examples](numbers/twin-primes/). At 100,000 inputs the counts are 12,837 distinct twin-prime pairs using absolute values and 11,804 with a quadratic that stays positive. These are lower bounds.

In his [31 December 2026 news update](https://shyamsundergupta.net/whatisnew.htm), Gupta names Rahid Zaman, Alan Zimmermann and Manas Agarwal for contributions to 39 and credits Manas Agarwal for improving the counts in 41. I count that announcement once, including the copy on his home page.

### George Sicherman · Hexomino pairs

Sicherman credits Manas Agarwal with help from OpenAI Codex on six more tables. For L shapes, the results include four smaller tilings and 81 impossibility proofs. At scale two they include new and smaller examples and 94 impossibility proofs. The rectangle table distinguishes my exclusions in blue from Mike Reid’s in red. The three tables with holes credit 27, 26 and 22 exclusions respectively. [All eleven tables and checks](tilings/hexomino-pairs/)

[L shapes](https://sicherman.net/n6l2/index.html) · [Rectangles](https://sicherman.net/n6rect2/index.html) · [Single-cell holes](https://sicherman.net/n6rect2holes/index.html) · [Domino holes](https://sicherman.net/n6rect2domholes/index.html) · [Either kind of hole](https://sicherman.net/n6rect2monodomholes/index.html) · [Scale 2](https://sicherman.net/n6scale2pair/index.html)

### Jaap Scherphuis · Tantrix

Neil O’Rourke found a three-loop solution of length 12 + 9 + 4 = 25 using the 14 three-colour tiles. [Jaap Scherphuis](https://www.jaapsch.net/puzzles/tantrix.htm) credits Manas Agarwal, with help from OpenAI Codex, with proving that 25 is optimal and finding all five solutions. Four are variations on O’Rourke’s arrangement. The fifth, pictured on the page, has lengths 9 + 8 + 8. [Proof and enumeration](puzzles/tantrix/)

### George Sicherman · New tilings

Sicherman credits Manas Agarwal with OpenAI Codex for [four pentacube pair boxes](https://sicherman.net/c5box2/c5oddbox2.html), the [45-piece R cake](https://sicherman.net/c5cake/index.html), and a [tiling of the 133-piece R box](https://sicherman.net/c5box/c5oddbox.html) whose size was reported by Mike Reid. His [heptiamond pentagon table](https://sicherman.net/m7pent2/index.html) also credits the pair solutions.

All five missing-corner tables credit Manas Agarwal with help from OpenAI Codex for tilings and proofs of impossibility. Adam Tareq is also credited for impossibility proofs. The tables cover contributions by several solvers. [Our results and checks](tilings/hexomino-pairs/)

[One corner](https://sicherman.net/n6cor1pair/index.html) · [Two adjacent corners](https://sicherman.net/n6cor2apair/index.html) · [Two opposite corners](https://sicherman.net/n6cor2opair/index.html) · [Three corners](https://sicherman.net/n6cor3pair/index.html) · [Four corners](https://sicherman.net/n6cor4pair/index.html)

### Leaps in Bounds · Affine line arrangements

On 28 December 2026, Leaps in Bounds [accepted](https://github.com/daniel-munro/leaps-in-bounds/pull/989) and [verified](https://github.com/daniel-munro/leaps-in-bounds/pull/990) three upper bounds for 10, 11 and 12 lines. The [three-page note](geometry/affine-line-sweeps/) builds on Deldor14’s earlier sweep model and points to the much smaller estimates in the project notes. OpenAI Codex developed the shorter record, formalized the argument and checked the numbers.

### Leaps in Bounds · Binary non-overlapping codes

On 28 December 2026, Leaps in Bounds [accepted](https://github.com/daniel-munro/leaps-in-bounds/pull/984) and [verified](https://github.com/daniel-munro/leaps-in-bounds/pull/987) six upper bounds for lengths 30 through 35. [Manas Agarwal’s contributor page](https://leapsinbounds.org/contributors/lostden/) lists the results. The [four-page note](words/non-overlap/) starts from Simon Blackburn’s argument and pinetail-a’s earlier formalization. OpenAI Codex found the refinement, wrote the Lean proofs and checked the arithmetic.

### Leaps in Bounds · Maximal determinants

On 28 December 2026, Leaps in Bounds [accepted](https://github.com/daniel-munro/leaps-in-bounds/pull/983) and [verified](https://github.com/daniel-munro/leaps-in-bounds/pull/985) 24 upper bounds for orders 23 through 119 congruent to 3 modulo 4, excluding 91. [Manas Agarwal’s contributor page](https://leapsinbounds.org/contributors/lostden/) lists all 24. The [five-page proof](matrices/block-determinants/) uses Ehlich’s block form and Lemmas 1 and 2 of [Ali Uyar’s preprint](https://doi.org/10.5281/zenodo.25122096), which reports stronger bounds. OpenAI Codex adapted the argument, formalized it and ran the checks. The [updated submission notes](https://github.com/daniel-munro/leaps-in-bounds/pull/986) identify the two lemmas.

On 28 December 2026, Leaps in Bounds [accepted](https://github.com/daniel-munro/leaps-in-bounds/pull/978) and [verified](https://github.com/daniel-munro/leaps-in-bounds/pull/979) six more determinant bounds at orders 34, 58, 70, 78, 94 and 106. [Manas Agarwal’s page](https://leapsinbounds.org/contributors/lostden/) lists them. OpenAI Codex derived the estimates, wrote the Lean proofs and ran the checks. The [four-page note](matrices/even-determinants/) credits pinetail-a for earlier formal results and cites Bryan Sanchez’s stronger numerical bounds for the first five orders.

On 28 December 2026, Leaps in Bounds [accepted](https://github.com/daniel-munro/leaps-in-bounds/pull/975) and [verified](https://github.com/daniel-munro/leaps-in-bounds/pull/976) 12 upper bounds for the [maximal determinant of a sign matrix](https://leapsinbounds.org/families/hadamard-maxdet/). The project credits [Manas Agarwal](https://leapsinbounds.org/contributors/lostden/). The [proof and exact values](matrices/determinant-bounds/) use pinetail-a’s spectral product bound and divisibility argument. OpenAI Codex found the projection argument, chose the parameters, wrote the formal proofs and ran the checks.

### Leaps in Bounds · Heilbronn triangle problem

On 28 December 2026, Leaps in Bounds [accepted](https://github.com/daniel-munro/leaps-in-bounds/pull/973) and [recorded verification of](https://github.com/daniel-munro/leaps-in-bounds/pull/974) 55 upper bounds. [Manas Agarwal’s page](https://leapsinbounds.org/contributors/lostden/) lists 28 for the triangle and 27 for the square. The [note and Lean code](geometry/heilbronn/) use calderaprime’s weighted inequalities. OpenAI Codex derived the new rational estimate, chose parameters, wrote the formal proofs and ran the checks.

### Leaps in Bounds · Covering designs

[Manas Agarwal’s contributor page](https://leapsinbounds.org/contributors/lostden/) lists all three results under new bounds.

[Three new lower bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/971) were merged on 28 December 2026 and [verified by the project](https://github.com/daniel-munro/leaps-in-bounds/pull/972). The certificates credit Manas Agarwal (@lostden) and identify OpenAI Codex as finding and formalizing the argument. [C(14,5,3) ≥ 40](https://leapsinbounds.org/constants/covering-design-14-5-3/) gives [C(15,6,4) ≥ 100](https://leapsinbounds.org/constants/covering-design-15-6-4/) and [C(16,7,5) ≥ 229](https://leapsinbounds.org/constants/covering-design-16-7-5/) by point deletion. [The note and Lean source](designs/covering-plane/) also discuss the separate stronger computational claim for the first problem.

### Mike Keith · Cadaeic.net

Mike Keith's [December 2026 update](https://www.cadaeic.net/primeq.htm#:~:text=2026%20December%20Update) to [The Prime Queen Attacking Problem](https://www.cadaeic.net/primeq.htm) credits Manas Agarwal for the results and illustrations, with assistance from OpenAI Codex. G. L. Honaker, Jr. posed the original problem.

Keith reproduces the [11 × 11, 12 × 12, 13 × 13 and 19 × 19 diagrams](boards/prime-queen/prime-queen-diagrams.pdf). The first two improve the earlier scores of 24 and 25 to the exact maxima of 29 and 32. He also describes the [square-board checks through side 200 and the classification of perfect rectangles](boards/prime-queen/). Extending the square-board result to every larger size remains a conjecture.

### Erich Friedman · Math Magic

* [Digit grids, June 2003](https://erich-friedman.github.io/mathmagic/0603.html) — Ulrich Schimke's common-divisor question and four grid entries.
* [Cube dissections, July 2014](https://erich-friedman.github.io/mathmagic/0714.html) — Friedman credits the side-133 counterexample, obtained by scaling George Sicherman’s side-19 dissection, and proofs of optimality for the listed values of f through side 29. He also credits two upper bounds and nine lower bounds, including f(409) ≥ 24. [Full list and checks](math-magic/README.txt)
* [Power grids, June 2011](https://erich-friedman.github.io/mathmagic/0611.html) — a lower bound of 42 billion rows and columns for a nontrivial powers-of-seven grid. Existence remains open.
* [Square tilings, May 2020](https://erich-friedman.github.io/mathmagic/0520.html) — an infinite family of three-square tilings and a lower bound for 4-and-7 pairs. The [finite search](math-magic/pairs.md) excludes up to 167 pairs, so the verified bound is **at least 168 pairs**.

### George Sicherman · Polycube oddities

The two [same-handed G constructions](solids/pentacubes/two-g-oddities.pdf) account for seven symmetry listings. A single solid can satisfy several symmetry conditions.

* The first solid appears under [CF6](https://sicherman.net/c5odd/c5cf6odd.html) and [H12](https://sicherman.net/c5odd/c5h12odd.html).
* The second appears under [BBC2](https://sicherman.net/c5odd/c5kodd.html), [AE8](https://sicherman.net/c5odd/c5ae8odd.html), [BFF8](https://sicherman.net/c5odd/c5bff8odd.html), [EF6](https://sicherman.net/c5odd/c5fodd.html) and [EEE6](https://sicherman.net/c5odd/c5eee6odd.html).
* The two [mixed constructions](solids/pentacubes/pair-oddities-and-tilings.pdf) are credited in the [4Q + 5X table](https://sicherman.net/c45odd2/) and the [G + X table](https://sicherman.net/c5odd2/). They use 69 and 91 pieces respectively.

### George Sicherman · Planar tilings

Sicherman's three December 27, 2026 updates credit Manas Agarwal and acknowledge assistance from OpenAI Codex.

* [Isolated Pentomino Pair Rectangles](https://sicherman.net/n5rectpairsep/index.html) credits the V/I and T/L solutions, with 224 and 240 pieces respectively, and the impossibility proofs for all 56 entries marked ×. In each pair only the second shape is isolated. [Drawings, placements and minimum-size checks](tilings/isolated-pentominoes/).
* [Rectangles with isolated trominoes](https://sicherman.net/n3iso-6rect2/index.html) and [L shapes with isolated trominoes](https://sicherman.net/n3iso6l/index.html) credit the exclusions for the same three hexominoes on each board type. See page 4 of the [proof](solids/pentacubes/pair-oddities-and-tilings.pdf) and the [corner checks](solids/pentacubes/tiling-checks.py).

## Other sources and priority

The [index](README.md) links to the problems and the notes identify earlier work. Several entries recheck known examples or improve a bound. A proof here does not by itself establish priority, editorial acceptance or independent peer review.

For the four-colour Tantrix result, see also [Rob Gardiner's independent proof of 136](https://github.com/renidrag/tantrix-136-proof). I make no priority claim for that maximum.

The common-figure exclusions, Disko model, equal-frequency counts and large odd-digit examples are additional computational notes. They are included on the strength of the arguments and checks supplied here.
