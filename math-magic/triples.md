# Tilings by connected groups of three squares

[Erich Friedman's May 2020 question](https://erich-friedman.github.io/mathmagic/0520.html) asks which square sizes can be combined into connected groups that tile a rectangle. Here the precise rule is that every group contains one square of each size. Groups may have different shapes, and each pair of consecutive squares within a group shares a positive length of edge.

## An infinite family

Choose an integer m ≥ 1. Set

    a = m(2m+1),   b = 2m(m+1),   c = (m+1)(2m+1)
    H = 2m(m+1)(2m+1),   W = a² + b² + c².

The W by H rectangle has a tiling by H groups. For instance, m = 2 gives a 469 by 60 rectangle made from 60 groups of sides 10, 12, 15. These triples are primitive because the consecutive differences are m and m+1. The m = 1 triple is listed on Friedman's page. The construction proves existence and makes no claim that these rectangles are smallest.

The idea is to use columns containing only one square size. A column of type A has width a and contains 2m+2 squares. Types B and C have widths b and c and contain 2m+1 and 2m squares respectively. Each group uses three consecutive columns.

## Choosing the columns

For j = 0, …, m−1, put d = m−j and e = j+1. Append these four blocks in order, repeating the whole procedure for each j. At every join, including joins between successive j's, merge the identical last and first letters into one column. A power means repetition of a word.

| Block | Columns | Range of h | List of start counts for each h |
| --- | --- | --- | --- |
| U | (CBA)^d CB | 0 … d−1 | 2(d−h), 2j+1+h, h+1 |
| V | (BCA)^d | 0 … d−1 | m+j+1−h, d−1−h, 2h+2 |
| R | (ACB)^e | 0 … e−1 | 2d+h, 2(j−h), h+1 |
| S | (BCA)^e BC | 0 … e−1 | e−h, 2m−j−1−h, 2h+2 |

The start count xᵢ is how many groups will use columns i, i+1, i+2. To form this list, concatenate each row's triples in increasing order of h. For V and R discard the last two numbers of that row. Insert a single zero between consecutive blocks, then append two zeros after the last block. Thus positive counts only select triples of distinct letters.

For each column i, the number of groups using it is xᵢ + xᵢ₋₁ + xᵢ₋₂, with missing terms set to zero. This equals the required number of squares. To check, within a block sum three consecutive entries in the table. For the first two columns of a block, the incoming and initial counts give the same identity. More explicitly, the preceding two entries are (j·2, 0) at U, (d, 0) at V, (2j+2, 0) at R and (2d+j, 0) at S. The last two positive counts in the final S are 1, 2m, giving column sizes 2m+1 and 2m after the two terminal zeros.

Counting the letters before merging gives 2m(m+1) copies of each, plus 2m extra B's and 2m extra C's. Merging removes m A's, 2m B's and m−1 C's. The numbers of columns of each type are therefore a, b and c. This gives the claimed width and H groups.

## Turning the counts into connected groups

Number all groups from zero in start-column order, breaking ties arbitrarily. Assign odd numbers to the bottom of the columns and even numbers to the top. The groups using any column form a consecutive interval of numbers, so each half has m or m+1 squares. In each half index the rows 0, 1, … from the closest outer edge of the rectangle.

Work from left to right. At a new column, forget the groups that ended in the previous column. Keep the continuing groups in the same rows when possible. If a half loses one row and its last row was occupied by a continuing group, there must be a vacant row among the first m rows because at most m groups continue. Move all continuing groups beyond that vacancy one row toward the outer edge. Then place the new groups anywhere in the remaining vacancies.

Every continuing square shares an edge segment with its predecessor. To see this, measure distance from the outer edge in units of H. In a column with r squares, row u occupies [u/r, (u+1)/r]. For equal row indices the intervals in neighboring columns with r and s squares overlap strictly, since u |r−s| < min(r,s). Here |r−s| ≤ 2 and u ≤ m, and when the difference is 2 the shorter column has only m rows per half, so u ≤ m−1. When compression moves u to u−1, the new column has s < r squares, hence u/r < u/s and (u−1)/s < (u+1)/r because u(r−s) < r+s. This proves strict overlap in all cases. All rows are used once, so the groups tile the rectangle.

The companion Python program constructs the groups and separately checks coverage, side lengths, and positive overlap. Running `python triples.py 2 --csv example.csv` writes one group per line in the 10, 12, 15 case.
