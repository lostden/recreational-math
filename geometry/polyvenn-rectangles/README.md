# Rectangular polyomino Venn diagrams for every composite order

[Read the four-page proof](Manas-Agarwal-PolyVenn-rectangles.pdf) · [Seven by 73 in numbers](seven-by-73.txt) · [Construct a diagram](rectangles.py) · [Check it](check.py)

Manas Agarwal with OpenAI Codex

How many sets can a Venn diagram have if it fits into three columns? Every positive even number works when the empty region lies outside the rectangle. More generally, for every composite number of sets there is a rectangle in which each nonempty membership pattern uses exactly one cell.

![Nine colored polyominoes in matching 7 by 73 rectangles](nine-sets.svg)

The nine grids have the same coordinates. Place them over each other. A point in just the first and third shapes has label 5, for instance. Every label from 1 to 511 occurs once. The sets A through I are bits 0 through 8.

## Two families

For any integer p ≥ 2 use height (2ⁿ − 1)/w and one of these widths.

| Width w | Number of sets n | Examples |
| --- | --- | --- |
| 2ᵖ − 1 | Any multiple of p starting at 2p | 3 × 1365, 7 × 73, 15 × 273 |
| 2ᵖ + 1 | Any positive multiple of 2p | 5 × 51, 9 × 455, 17 × 3855 |

The starting rectangle for n = 2p comes from Theorem 7 of [Bultena, Klimesh and Ruskey (2012)](https://jocg.org/index.php/jocg/article/view/2954). Their final question asks for a further infinite family. The construction here replaces each row by a block of rows. Alternate blocks run in opposite directions. A short extra rectangle at the top supplies the missing labels. Three small tables suffice for all orders.

[John Seamons (2026)](https://doi.org/10.5281/zenodo.23461432) gives several individual rectangles including 7 × 73. The illustration above was generated from the induction in this note. I make no priority claim for the individual examples. The construction leaves open the general case of prime n with 2ⁿ − 1 composite.

[An extension through 23 sets](extensions/) covers every dimension pair in that range and gives new infinite families, including widths 23, 89, 47 and 178,481.

## Reproduce the results

Python 3.10 or later, standard library only. Run these in this directory.

```text
python check.py
python rectangles.py minus 3 9
python rectangles.py plus 3 12
```

The program takes a family, p and n. Output grows exponentially in n. The checker verifies the finite tables, constructs both families through 18 sets, and tests two 20-set examples. It checks all labels and traces every exposed unit edge to make sure each boundary is a single simple cycle. The proof for arbitrary orders is in the note.

I used OpenAI Codex to find the blocks, derive the construction and proof, and prepare and check the diagrams, text and code. The code is MIT licensed. The note and drawings are CC BY 4.0.
