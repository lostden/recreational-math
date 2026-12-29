# The smallest odd box for A and R

[George Sicherman’s pair table](https://sicherman.net/c5box2/c5oddbox2.html) credits A + G, A + R, G + R and G + R′. His [single-piece table](https://sicherman.net/c5box/c5oddbox.html) distinguishes Mike Reid’s report of the 133-piece R box from my tiling of it. Both pages acknowledge OpenAI Codex.

[Proof and nine layers](Manas-Agarwal-A-R-odd-box.pdf) · [Coordinates](A-R.txt) · [George Sicherman's table](https://sicherman.net/c5box2/c5oddbox2.html)

Manas Agarwal with OpenAI Codex

The A + R entry had a question mark when I checked on 28 December 2026. A **5 × 5 × 9** box works with 18 copies of A and 27 copies of R, all of the same hand. To use the other hand of R, reflect the entire box. A is achiral.

## Why the size is optimal

Look at the triples of coordinate parities taken by each piece. Both use five different triples, and a translation or rotation never merges two such triples. In an odd box of dimensions $a,b,c$, the number of cells with three even coordinates (starting from zero) is $(a+1)(b+1)(c+1)/8$. This cannot exceed $abc/5$. The note shows by hand why this rules out every smaller box. The script also checks all 63 smaller triples of positive odd dimensions whose product is a multiple of five, including those of thickness one.

## Reproduce the result

In this directory run `python checkbox.py` and then `python findar.py`. Both use only the Python standard library. The first checks each tile against the proper rotations, verifies complete disjoint coverage and tests the lower bound. The second searches from the first empty cell and reproduces the 45 placements. At this volume each placement must cover one all-even cell.

The first line of [A-R.txt](A-R.txt) gives the lengths in layer, row and column order. Each subsequent line gives the piece type and the five cell coordinates. The line number after the header is the label in the drawing. The coordinate templates specify the hand unambiguously.

I used OpenAI Codex as co-contributor to find the tiling, develop the parity proof, write the programs and draw the layers. The note, drawings and coordinates are CC BY 4.0. The code is MIT licensed.

See also [the two smallest odd boxes for G and R](g-and-r/), including the 133-piece all-R box and two exchanges.

[The smallest odd box for A and G](a-and-g/) has 117 pieces. Its three even layers each split into 39 L trominoes.
