# Hexomino pairs in eleven tables

George Sicherman credits Manas Agarwal with help from OpenAI Codex on all eleven tables linked below. The five missing-corner tables include tilings and impossibility proofs. The other six cover L shapes, rectangles, three kinds of holes and shapes at twice the scale. Several solvers contributed, including Adam Tareq and Mike Reid.

**Manas Agarwal with OpenAI Codex**

[Read the proofs and illustrated gallery](Manas-Agarwal-Hexomino-pairs.pdf) · [Results](Manas-Agarwal-Hexomino-results.csv) · [Placements](Manas-Agarwal-Hexomino-placements.csv) · [Checker](Manas-Agarwal-Hexomino-checks.txt)

I compared these results with George Sicherman’s pages on 28 December 2026. They cover 798 table entries involving 274 different pairs. Of the question marks, 706 are impossible and 86 have tilings. Six more entries have smaller tilings. A single pair can contribute to several tables. The drawings establish upper bounds. The finite exclusion tests cover all dimensions.

One example is a 43 × 19 rectangle missing a corner. It takes 53 copies of No. 17 and 83 of No. 18. The same drawing improves the L from 240 to 136 pieces.

![A 43 by 19 rectangle with one corner removed](drawings/C1-17-18.svg)

| Key | George’s table | Impossible | Question marks tiled | Improved |
| --- | --- | ---: | ---: | ---: |
| C1 | [One missing corner](https://sicherman.net/n6cor1pair/index.html) | 114 | 22 | 0 |
| C2o | [Two opposite corners](https://sicherman.net/n6cor2opair/index.html) | 77 | 5 | 0 |
| C2a | [Two neighboring corners](https://sicherman.net/n6cor2apair/index.html) | 120 | 17 | 0 |
| C3 | [Three missing corners](https://sicherman.net/n6cor3pair/index.html) | 57 | 28 | 0 |
| C4 | [Four missing corners](https://sicherman.net/n6cor4pair/index.html) | 72 | 9 | 0 |
| L | [L shapes](https://sicherman.net/n6l2/index.html) | 81 | 0 | 4 |
| R | [Rectangles](https://sicherman.net/n6rect2/index.html) | 16 | 0 | 0 |
| M | [Single-cell holes](https://sicherman.net/n6rect2holes/index.html) | 27 | 0 | 0 |
| D | [Domino holes](https://sicherman.net/n6rect2domholes/index.html) | 26 | 0 | 0 |
| MD | [Either kind of hole](https://sicherman.net/n6rect2monodomholes/index.html) | 22 | 0 | 0 |
| S2 | [Shapes at scale 2](https://sicherman.net/n6scale2pair/index.html) | 94 | 5 | 2 |

## Verification

Put both CSV files and the text file together. Run the text file with Python 3.10 or later. No packages or network connection are needed.

```sh
python Manas-Agarwal-Hexomino-checks.txt
```

The script checks 19,377 placements, including the L entries repeated from C1. It generates every rotation and reflection of the numbered pieces. It checks exact coverage for each rectangle and the required missing cells, or a connected union of complete 2 × 2 blocks for S2. The scale-two results use the main table, which permits holes.

The proofs on pages 3–5 explain the finite searches. `depth` bounds the short cases handled explicitly and specifies a band depth for the remaining cases. For the corner tables `strip` specifies the actual depth of the band. `edge` counts removed endpoints, with 3 standing for one endpoint read in reverse. S2 uses a band in block coordinates with `slope` and `extra` giving its direction and additional layers checked for collisions. Each exclusion is independently reproducible without the original search logs.

## Individual drawings

The pairs link to scalable SVGs. Blue shows the first shape and orange the second. Coordinates in the CSV start at the upper left, with x increasing to the right and y downwards. [draw.py](draw.py) recreates the SVGs from the placements. Page numbers refer to the PDF.

| Key | Pair and drawing | Outside size | Previous | Pieces | Page |
| --- | --- | ---: | ---: | ---: | ---: |
| C1 | [3, 6](drawings/C1-03-06.svg) | 31 × 13 | ? | 67 | 7 |
| C1 | [3, 30](drawings/C1-03-30.svg) | 103 × 13 | ? | 223 | 7 |
| C1 | [4, 30](drawings/C1-04-30.svg) | 85 × 13 | ? | 184 | 7 |
| C1 | [5, 10](drawings/C1-05-10.svg) | 41 × 17 | ? | 116 | 8 |
| C1 | [6, 9](drawings/C1-06-09.svg) | 35 × 17 | ? | 99 | 8 |
| C1 | [6, 15](drawings/C1-06-15.svg) | 73 × 13 | ? | 158 | 8 |
| C1 | [6, 16](drawings/C1-06-16.svg) | 89 × 17 | ? | 252 | 9 |
| C1 | [6, 22](drawings/C1-06-22.svg) | 115 × 13 | ? | 249 | 9 |
| C1 | [6, 26](drawings/C1-06-26.svg) | 199 × 19 | ? | 630 | 10 |
| C1 | [6, 32](drawings/C1-06-32.svg) | 59 × 23 | ? | 226 | 10 |
| C1 | [8, 13](drawings/C1-08-13.svg) | 37 × 13 | ? | 80 | 11 |
| C1 | [9, 30](drawings/C1-09-30.svg) | 59 × 17 | ? | 167 | 11 |
| C1 | [10, 12](drawings/C1-10-12.svg) | 23 × 17 | ? | 65 | 11 |
| C1 | [10, 15](drawings/C1-10-15.svg) | 77 × 17 | ? | 218 | 11 |
| C1 | [10, 17](drawings/C1-10-17.svg) | 49 × 19 | ? | 155 | 12 |
| C1 | [13, 28](drawings/C1-13-28.svg) | 53 × 11 | ? | 97 | 12 |
| C1 | [14, 23](drawings/C1-14-23.svg) | 55 × 13 | ? | 119 | 12 |
| C1 | [14, 35](drawings/C1-14-35.svg) | 59 × 17 | ? | 167 | 12 |
| C1 | [17, 18](drawings/C1-17-18.svg) | 43 × 19 | ? | 136 | 13 |
| C1 | [17, 32](drawings/C1-17-32.svg) | 29 × 17 | ? | 82 | 13 |
| C1 | [18, 30](drawings/C1-18-30.svg) | 29 × 23 | ? | 111 | 13 |
| C1 | [24, 29](drawings/C1-24-29.svg) | 23 × 11 | ? | 42 | 13 |
| C2o | [3, 34](drawings/C2o-03-34.svg) | 136 × 14 | ? | 317 | 14 |
| C2o | [6, 16](drawings/C2o-06-16.svg) | 89 × 16 | ? | 237 | 14 |
| C2o | [9, 19](drawings/C2o-09-19.svg) | 41 × 16 | ? | 109 | 15 |
| C2o | [10, 30](drawings/C2o-10-30.svg) | 59 × 22 | ? | 216 | 15 |
| C2o | [15, 17](drawings/C2o-15-17.svg) | 122 × 19 | ? | 386 | 15 |
| C2a | [3, 34](drawings/C2a-03-34.svg) | 112 × 14 | ? | 261 | 16 |
| C2a | [3, 35](drawings/C2a-03-35.svg) | 86 × 13 | ? | 186 | 16 |
| C2a | [6, 15](drawings/C2a-06-15.svg) | 146 × 13 | ? | 316 | 16 |
| C2a | [6, 16](drawings/C2a-06-16.svg) | 65 × 16 | ? | 173 | 17 |
| C2a | [6, 22](drawings/C2a-06-22.svg) | 128 × 13 | ? | 277 | 17 |
| C2a | [6, 26](drawings/C2a-06-26.svg) | 398 × 16 | ? | 1,061 | 18 |
| C2a | [6, 32](drawings/C2a-06-32.svg) | 77 × 16 | ? | 205 | 19 |
| C2a | [10, 12](drawings/C2a-10-12.svg) | 58 × 11 | ? | 106 | 19 |
| C2a | [10, 15](drawings/C2a-10-15.svg) | 52 × 17 | ? | 147 | 19 |
| C2a | [10, 17](drawings/C2a-10-17.svg) | 50 × 19 | ? | 158 | 19 |
| C2a | [10, 30](drawings/C2a-10-30.svg) | 56 × 22 | ? | 205 | 20 |
| C2a | [15, 17](drawings/C2a-15-17.svg) | 106 × 20 | ? | 353 | 20 |
| C2a | [15, 30](drawings/C2a-15-30.svg) | 74 × 19 | ? | 234 | 21 |
| C2a | [17, 18](drawings/C2a-17-18.svg) | 38 × 19 | ? | 120 | 21 |
| C2a | [17, 27](drawings/C2a-17-27.svg) | 52 × 17 | ? | 147 | 21 |
| C2a | [18, 30](drawings/C2a-18-30.svg) | 52 × 20 | ? | 173 | 21 |
| C2a | [22, 30](drawings/C2a-22-30.svg) | 137 × 22 | ? | 502 | 22 |
| C3 | [1, 11](drawings/C3-01-11.svg) | 123 × 11 | ? | 225 | 22 |
| C3 | [1, 19](drawings/C3-01-19.svg) | 27 × 15 | ? | 67 | 23 |
| C3 | [3, 10](drawings/C3-03-10.svg) | 39 × 13 | ? | 84 | 23 |
| C3 | [3, 27](drawings/C3-03-27.svg) | 135 × 11 | ? | 247 | 23 |
| C3 | [3, 28](drawings/C3-03-28.svg) | 75 × 13 | ? | 162 | 23 |
| C3 | [3, 30](drawings/C3-03-30.svg) | 75 × 15 | ? | 187 | 24 |
| C3 | [3, 35](drawings/C3-03-35.svg) | 67 × 15 | ? | 167 | 24 |
| C3 | [6, 15](drawings/C3-06-15.svg) | 69 × 13 | ? | 149 | 24 |
| C3 | [6, 16](drawings/C3-06-16.svg) | 63 × 19 | ? | 199 | 24 |
| C3 | [6, 22](drawings/C3-06-22.svg) | 79 × 15 | ? | 197 | 25 |
| C3 | [6, 32](drawings/C3-06-32.svg) | 59 × 21 | ? | 206 | 25 |
| C3 | [8, 13](drawings/C3-08-13.svg) | 75 × 13 | ? | 162 | 25 |
| C3 | [9, 19](drawings/C3-09-19.svg) | 21 × 13 | ? | 45 | 25 |
| C3 | [9, 22](drawings/C3-09-22.svg) | 57 × 13 | ? | 123 | 26 |
| C3 | [10, 15](drawings/C3-10-15.svg) | 105 × 17 | ? | 297 | 26 |
| C3 | [10, 16](drawings/C3-10-16.svg) | 51 × 13 | ? | 110 | 26 |
| C3 | [13, 28](drawings/C3-13-28.svg) | 33 × 13 | ? | 71 | 27 |
| C3 | [13, 29](drawings/C3-13-29.svg) | 21 × 13 | ? | 45 | 27 |
| C3 | [13, 34](drawings/C3-13-34.svg) | 39 × 13 | ? | 84 | 27 |
| C3 | [15, 17](drawings/C3-15-17.svg) | 213 × 19 | ? | 674 | 28 |
| C3 | [15, 30](drawings/C3-15-30.svg) | 53 × 21 | ? | 185 | 28 |
| C3 | [16, 17](drawings/C3-16-17.svg) | 45 × 19 | ? | 142 | 29 |
| C3 | [16, 19](drawings/C3-16-19.svg) | 23 × 15 | ? | 57 | 29 |
| C3 | [16, 29](drawings/C3-16-29.svg) | 39 × 11 | ? | 71 | 29 |
| C3 | [16, 31](drawings/C3-16-31.svg) | 21 × 17 | ? | 59 | 29 |
| C3 | [16, 33](drawings/C3-16-33.svg) | 27 × 17 | ? | 76 | 30 |
| C3 | [17, 27](drawings/C3-17-27.svg) | 83 × 15 | ? | 207 | 30 |
| C3 | [22, 30](drawings/C3-22-30.svg) | 135 × 21 | ? | 472 | 30 |
| C4 | [3, 34](drawings/C4-03-34.svg) | 112 × 28 | ? | 522 | 31 |
| C4 | [6, 16](drawings/C4-06-16.svg) | 65 × 32 | ? | 346 | 31 |
| C4 | [6, 26](drawings/C4-06-26.svg) | 398 × 32 | ? | 2,122 | 32 |
| C4 | [6, 32](drawings/C4-06-32.svg) | 35 × 20 | ? | 116 | 32 |
| C4 | [10, 30](drawings/C4-10-30.svg) | 38 × 14 | ? | 88 | 33 |
| C4 | [15, 17](drawings/C4-15-17.svg) | 101 × 20 | ? | 336 | 33 |
| C4 | [15, 30](drawings/C4-15-30.svg) | 68 × 20 | ? | 226 | 34 |
| C4 | [17, 34](drawings/C4-17-34.svg) | 62 × 20 | ? | 206 | 34 |
| C4 | [18, 30](drawings/C4-18-30.svg) | 38 × 26 | ? | 164 | 34 |
| L | [6, 15](drawings/L-06-15.svg) | 73 × 13 | 188 | 158 | 8 |
| L | [6, 32](drawings/L-06-32.svg) | 59 × 23 | 328 | 226 | 10 |
| L | [10, 17](drawings/L-10-17.svg) | 49 × 19 | 208 | 155 | 12 |
| L | [17, 18](drawings/L-17-18.svg) | 43 × 19 | 240 | 136 | 13 |
| S2 | [1, 34](drawings/S2-01-34.svg) | 22 × 18 | ? | 46 | 35 |
| S2 | [1, 35](drawings/S2-01-35.svg) | 24 × 16 | ? | 44 | 35 |
| S2 | [3, 20](drawings/S2-03-20.svg) | 14 × 12 | 40 | 28 | 35 |
| S2 | [11, 33](drawings/S2-11-33.svg) | 42 × 16 | ? | 64 | 36 |
| S2 | [16, 25](drawings/S2-16-25.svg) | 10 × 12 | 24 | 16 | 36 |
| S2 | [20, 30](drawings/S2-20-30.svg) | 18 × 16 | ? | 28 | 36 |
| S2 | [30, 35](drawings/S2-30-35.svg) | 20 × 20 | ? | 48 | 36 |

I used OpenAI Codex to search for tilings, develop proofs, write and run the checks and prepare the diagrams. Code is MIT licensed. The note, data and illustrations are CC BY 4.0 under the repository terms.
