# Polyiamond pairs in six tables

[George Sicherman’s heptiamond pentagons](https://sicherman.net/m7pent2/index.html) credits Manas Agarwal with help from OpenAI Codex for some of the pairs.

**Manas Agarwal with OpenAI Codex**

[Read the illustrated proofs](Manas-Agarwal-Polyiamond-pairs.pdf) · [Results](Manas-Agarwal-Polyiamond-results.csv) · [Placements](Manas-Agarwal-Polyiamond-placements.csv) · [Checker](Manas-Agarwal-Polyiamond-checks.txt)

The 40 question marks in George Sicherman’s pentiamond and heptiamond triangle table all give impossibilities. For 5Q and 7S, neither side alone settled the question. Covering the rhombus at a common corner of the two sides gives 6,174 possibilities. None extends along both sides. Page 4 of the note has the diagram and argument.

Across all six tables I get 890 exclusions, one new pentagon and two smaller ones. The 893 entries involve 483 distinct pairs. The comparison is with the pages as read on 28 December 2026. Each tiling is an upper bound.

| Key | George’s table | Impossible | Question marks tiled | Improved |
| --- | --- | ---: | ---: | ---: |
| P | [Heptiamond parallelograms](https://sicherman.net/m7par2/index.html) | 195 | 0 | 0 |
| T | [Heptiamond trapezia](https://sicherman.net/m7trap2/index.html) | 221 | 0 | 0 |
| F | [Heptiamond pentagons](https://sicherman.net/m7pent2/index.html) | 193 | 1 | 2 |
| A57 | [Pentiamond and heptiamond triangles](https://sicherman.net/mtriangle2/t57.html) | 40 | 0 | 0 |
| A67 | [Hexiamond and heptiamond triangles](https://sicherman.net/mtriangle2/t67.html) | 219 | 0 | 0 |
| F57 | [Pentiamond and heptiamond pentagons](https://sicherman.net/m5-7pent2/index.html) | 22 | 0 | 0 |

## Three heptiamond pentagons

Blue marks the first shape and orange the second. The dark lines separate pieces. An outside parallelogram of width *w* and height *h* with a corner triangle of side *k* removed has 2*wh* − *k*² unit triangles.

| Pair | Former entry | Here | Width | Height | Cut |
| --- | ---: | ---: | ---: | ---: | ---: |
| [I and Z](drawings/F-IZ.svg) | 23 | 17 | 15 | 4 | 1 |
| [I and U](drawings/F-IU.svg) | 43 | 41 | 18 | 8 | 1 |
| [H and V](drawings/F-HV.svg) | ? | 52 | 19 | 10 | 4 |

![Fifteen I pieces and two Z pieces](drawings/F-IZ.svg)

![Thirty-seven I pieces and four U pieces](drawings/F-IU.svg)

![Forty-three H pieces and nine V pieces](drawings/F-HV.svg)

## Verification

Save both CSV files and the checker in one directory. Run these commands with Python 3.10 or later, with assertions enabled. They use only the standard library and do not access the network.

```sh
python Manas-Agarwal-Polyiamond-checks.txt
python draw.py
```

The checker generates rotations and reflections of all 40 pieces and verifies complete, disjoint coverage by the 110 placements. It repeats all the impossibility tests. The finite graphs have no length cutoff. The second command regenerates the three SVGs.

The digit before each letter is the number of unit triangles. The results file uses `wedge` for a 60° corner, `straight` for an ordinary band and `slope` for one ending in a taper. For `both` use `depth` and `slope_depth` for the two bounds on page 6. For `two sides` see page 4. The key to placements and coordinates is on page 2. Page 8 lists the entries that remain open in this comparison.

I used OpenAI Codex to search for tilings, develop proofs, write and run the checks and prepare the diagrams. Code is MIT licensed. The note, data and illustrations are CC BY 4.0 under the repository terms.
