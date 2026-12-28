# Rectangular polyomino Venn diagrams through 23 sets

[Seven-page proof with diagrams](Manas-Agarwal-PolyVenn-families.pdf) · [All 43 stored rectangles](seeds.csv) · [Earlier construction](../)

Manas Agarwal with OpenAI Codex

Every nonempty subset of the letters occurs once. Each letter forms a polyomino bounded by one simple closed curve. The empty region lies outside the rectangle, following the ESO convention of [Bultena, Klimesh and Ruskey](https://jocg.org/index.php/jocg/article/view/2954).

For n ≤ 23, every factorization of 2ⁿ − 1 into two factors greater than one works. There are **86** such dimension pairs up to transposition. The eleven-set example is 23 × 89. The largest file represents a 47 × 178,481 diagram on 23 sets with 8,388,607 distinct labels.

A side test lets me add the same number of sets again and again. For every odd width w ≥ 3 whose least period r satisfies r ≤ 23, take **any multiple of r** for n provided the other side is greater than one. The period is the smallest positive r for which w divides 2ʳ − 1. This works for 145 widths, with no upper limit on n.

Two additional families use widths (2ʳ − 1)/(2ᵖ ± 1) whenever the denominator is a proper divisor and p ≥ 2. Every positive multiple of r works and there is no bound on r. For example the width 455 from 4095/9 works for 12, 24, 36, … sets. This still leaves the general question of arbitrary factorizations open.

## Try a diagram

Use Python 3.10 or later with its standard library. Keep [rectangles.py](../rectangles.py) and [check.py](../check.py) one directory above this folder. Run from here with assertions enabled.

```text
python catalog.py 11 23
python catalog.py 22 89 47000 22
python catalog.py 120 341 1275 123
python catalog.py census 23
python verify.py 23 --quick
python verify.py 23
```

The first command prints 89 rows of 23 membership masks. Bit 0 stands for A. With two more arguments the program returns just the cell at that zero-based row and column, so large examples do not require building the whole grid. The program implements these families and can also use other supplied seeds if they pass the side tests.

The quick check covers the blocks, cap conditions, swaps, sample constructions, and the census of all widths. The last command also reads every stored mask, checks the full list of labels, and walks every directed boundary edge of every set. It checks the four rectangles made by doubling as well. Allow time for the larger cases. Use `python packed.py 23` to walk just the 23-set example.

## Data and search

Each file is an XZ stream containing n bit planes, starting with bit 0. In each plane the cells are in row order. In each byte the first cell occupies the low bit. A final zero bit pads each plane. The unpacker checks the data in file order. The diagram builder may reflect either axis to put the two useful sides at the bottom and left. The CSV lists file sizes and SHA-256 values. Together the files take about 118 MB.

The proof needs the stored answers, not a reproduction of the search. [jumps.cpp](jumps.cpp) is the optional C++20 search program for large diagrams. It fills one bit plane at a time, balancing the labels and swapping bits within a class. For a small example compile with `c++ -O3 -std=c++20 jumps.cpp -o jumps` and try `./jumps 11 23 13562 trial 120`. The time limit is in seconds. A run may stall or give a different answer. Only the final bit gives a complete diagram, and the side test is a further condition.

Some dimensions were known. In particular [John Seamons](https://doi.org/10.5281/zenodo.23461432) already gives an 11 × 93 diagram. I make no priority claim for the individual sizes. I used OpenAI Codex in developing the proofs, finding and checking diagrams, and preparing the note and code. Code is MIT licensed. The note and diagrams are CC BY 4.0.
