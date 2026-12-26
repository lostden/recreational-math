# The 4-and-7 rectangle problem

[Erich Friedman's May 2020 Math Magic](https://erich-friedman.github.io/mathmagic/0520.html) asks whether any rectangle can be tiled by pairs consisting of a 4×4 square touching a 7×7 square. Jonas Seiler reported a search through 20 pairs in his [2021 KIT thesis, conclusion on p. 39](https://i11www.iti.kit.edu/_media/teaching/theses/ba-seiler-21.pdf).

**Computer-assisted lower bound.** Any solution needs at least 168 pairs. This search allows even a single point of contact between partners. It allows the shapes of different pairs to vary. Existence for arbitrary size remains open in this analysis.

## Why the search covers every rectangle in range

1. All square edges line up with the rectangle's axes. Starting at the boundary, alignment propagates across every positive-length shared edge. One can reach each square along a path avoiding the finitely many corners. A generic line parallel to either axis then traverses whole widths of squares, so all side coordinates measured from the rectangle's corner are integers.
2. With n pairs the area is 65n. The program tries all integer factor pairs w ≤ h of this area.
3. In a horizontal row of unit cells let A and B count the squares of sides 4 and 7 respectively. Then 4A + 7B = w, so A is at least the least nonnegative residue of 2w modulo 7, and B at least that of 3w modulo 4. Their averages over rows are 4n/h = 4w/65 and 7n/h = 7w/65. Reject any width where a minimum exceeds its average. Apply the same test to h.
4. Give cell (x,y) weight i^x · z^y, where i² = −1 and z is a primitive seventh root of unity. A 4-square sums to zero along each row and a 7-square along each column. The board sum factors as two geometric sums, so 4 divides w or 7 divides h. Swapping the two weights likewise requires 7 to divide w or 4 to divide h.

## Why the search covers every tiling

Always fill the leftmost unfilled unit cell in the lowest unfinished row. A square covering this cell must start there, because a square extending left or down would overlap an occupied cell or leave the board. Try both possible sizes. The filled region in every column is a bottom interval, so its height suffices to detect overlaps. Reject if either the remaining gap in that row up to the next occupied cell or the remaining vertical distance to the top cannot be written as a sum of 4s and 7s. Each would have to be filled with whole widths along a line of cells.

Whenever the lowest unfinished row rises to y, every square whose top lies strictly below y has all its potential partners already placed. These squares must admit distinct touching partners of the opposite size. The checker uses augmenting paths to maintain this necessary matching from closed squares to placed squares, considering the two directions independently. It can rearrange earlier assignments. No possible pairing is fixed prematurely. At a completed rectangle it checks for a perfect matching from all 4-squares to all 7-squares.

## Reproduction

Run `python pairs.py` with Python 3.9 or later. The default range starts at 1 and ends at 167 pairs. The search examined 21 candidate rectangle dimensions and 7,251,570 nodes with no solution. For the stricter rule requiring a positive length of shared edge, use `python pairs.py --edges-only`. To change the upper bound use `--limit`. No third-party packages are required.
