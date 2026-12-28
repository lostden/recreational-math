# Which rectangles have Partridge number below eight?

**Manas Agarwal with OpenAI Codex**

[Illustrated proof](Manas-Agarwal-Partridge-rectangles.pdf) · [All 502 cases](Manas-Agarwal-Partridge-cases.csv) · [Placements](Manas-Agarwal-Partridge-placements.csv)

Patrick Hamlyn and Erich Friedman asked for the other rectangles of Partridge number below eight in [Open Question 1 of *Partridge Numbers*](https://erich-friedman.github.io/papers/partridge/partridge.html). All six examples were already known. See [Math Magic, August 2002](https://erich-friedman.github.io/mathmagic/0802.html) for the earlier work of Bill Cutler, Patrick Hamlyn and others, including the 8 by 3 packing. I have classified this entry as an independent verification of a known result. The two searches and the finite reduction below check completeness.

| Partridge number | Ratio of long side to short side |
| ---: | --- |
| 6 | 3 to 1 |
| 7 | 2 to 1, 3 to 2, 4 to 1, 4 to 3, 8 to 3 |
| 8 | Every other ratio, including the square |

![An order-seven packing of the 8 by 3 rectangle](drawings/order-7-8x3.svg)

At order *n* we use *k* copies at scale *k* for every *k* from 1 to *n*. Write *N* = *n*(*n* + 1)/2. If a piece is turned, a line through it gives *N* = *u* + *vr*, where *r* ≥ 1 is the aspect ratio, *u* and *v* are nonnegative integers and *v* is positive. In lowest terms the numerator of *r* cannot exceed *N*. With no turned pieces the packing would reduce to a square packing. This leaves 502 order and ratio combinations through order seven. Both searches agree on all 495 exclusions and all seven successes.

For a parallelogram, any tile edge direction must occur on the outer boundary. Apply a linear map that sends the two unit edge directions to perpendicular unit vectors. If reflections are allowed, this gives exactly the same classification as for rectangles. If only translations and rotations are allowed, every nonrectangular parallelogram has number 8. See page 2 of the proof.

## Drawings

Each link gives a scalable diagram. Numbers on the pieces show the scale. The drawings transpose the coordinates in the placements file. In the file the origin is at the lower left and the outside width is the shorter dimension.

| Order | Ratio and drawing | Board | Pieces |
| ---: | --- | ---: | ---: |
| 6 | [3 to 1](drawings/order-6-3x1.svg) | 63 × 21 | 21 |
| 7 | [2 to 1](drawings/order-7-2x1.svg) | 56 × 28 | 28 |
| 7 | [3 to 1](drawings/order-7-3x1.svg) | 84 × 28 | 28 |
| 7 | [3 to 2](drawings/order-7-3x2.svg) | 84 × 56 | 28 |
| 7 | [4 to 1](drawings/order-7-4x1.svg) | 112 × 28 | 28 |
| 7 | [4 to 3](drawings/order-7-4x3.svg) | 112 × 84 | 28 |
| 7 | [8 to 3](drawings/order-7-8x3.svg) | 224 × 84 | 28 |
| 8 | [1 to 1](drawings/order-8-1x1.svg) | 36 × 36 | 36 |

## Checking the result

First, run `python check.py` with Python 3.10 or later. It uses the standard library to check the list of ratios and the eight positive drawings, including the order-eight square. Run `python draw.py` to regenerate the SVGs. The short check alone cannot certify the exclusions.

Compile both C++17 programs to repeat the full finite search. Each program also works on its own. The first fills left corners and the second fills right corners, with a separate test of all horizontal spans. The programs only stop early on a successful packing in these runs. The CSV counts include successful terminal calls in the second search only.

```sh
c++ -O3 -std=c++17 sky.cpp -o sky
c++ -O3 -std=c++17 audit.cpp -o audit
python check.py ./sky ./audit
```

Running `./audit 8` produces the separate square witness. Values of order 2 through 7 in either program enumerate all the reduced ratios at that order. The optional trial limit in `sky.cpp` was not used for the reported cases. A limited run cannot prove an exclusion.

I used OpenAI Codex to develop the argument, write and run the searches and checks and prepare the diagrams and note. Code is MIT licensed. The proof, diagrams and data are CC BY 4.0 under the repository terms.
