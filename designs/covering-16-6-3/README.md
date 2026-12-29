# At least 37 sets of six are needed on 16 points

Leaps in Bounds cites this note for [C(16,6,3) ≥ 37](https://leapsinbounds.org/constants/covering-design-16-6-3/). This is a [literature entry](https://github.com/daniel-munro/leaps-in-bounds/pull/1006).

**Manas Agarwal with OpenAI Codex · 28 December 2026**

[Three-page proof](Manas-Agarwal-Covering-16-6-3.pdf) · [Five representative links](links16.txt) · [Agreement counts](agreement.txt)

The [Leaps in Bounds page](https://leapsinbounds.org/constants/covering-design-16-6-3/) gave 35 to 38 when I checked on 28 December. This computer-assisted argument gives **37 ≤ C(16,6,3) ≤ 38**. Whether 37 blocks work is still open here. The lower bound is available for independent review.

## How to run the checks

The programs use a C++20 compiler and Python 3.10 or later. They need only the standard libraries. Run from this directory. The checkers compare mathematical objects, with no random choices. On Windows use the corresponding `.exe` files and redirect the generated lists to plain ASCII or UTF-8 text.

```sh
c++ -std=c++20 -O3 dual16.cpp -o dual16
c++ -std=c++20 -O3 matching16.cpp -o matching16
./dual16 > rows.txt
python3 isolate16.py links16.txt rows.txt
./matching16 links16.txt
python3 example.py
```

The first enumeration fills each remaining row with a subset of the remaining points. An alternative enumerates the remaining point supports one at a time. A separate comparison program orders shared rows by membership strings. The Python agreement test is slower than the C++ version.

```sh
c++ -std=c++20 -O3 columns16.cpp -o columns16
./columns16 > columns.txt
python3 isolate16.py links16.txt columns.txt
python3 overlap.py links16.txt
```

Both enumeration outputs, sorted within each line and then across lines, agree. Both are checked against the same five representatives. [Compare the counts](link-counts.txt). The C++ and Python agreement checks each eliminate all choices in two steps. The Python program also prints the number of different membership profiles.

## What is enumerated

Deleting a point from the blocks through it leaves a link. If at most 36 blocks work, at least eight points must have degree 13. Each of their links has 13 different five-point rows covering every pair of the other 15 points. A support mask uses bit *j* if the corresponding point belongs to row *j*, for *j* from 0 to 12.

For a point occurring four times there are 16 meetings with 14 partners, so only two can be repeats. The enumerations begin with these light points, ordering their masks and breaking ties between rows with equal prefixes. The row-based program orders the remaining points by their first differing row. The column-based program sorts the high-degree masks. Both conventions retain a representative of every possibility. The 22,100 completed lists admit explicit bijections to the five representatives, checked by comparing the full multiset of rows after projecting to the matched points. The five representatives themselves have different intersection patterns.

Fix a link at a tight point *x*. For a second tight point *y*, align its shared rows with the fixed link and try every bijection preserving shared-row membership. Its remaining blocks are a choice at *y*. For any third tight point *z*, the blocks through *y* and *z* missing *x* must be the same from both perspectives. There must be at least six such partners for every genuine choice. One pass leaves 88 of 1,615,760 choices. The second leaves none.

## Sources and credit

The initial lower bound of 35 follows from [the earlier bound for C(15,5,2)](https://github.com/daniel-munro/leaps-in-bounds/blob/1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39/certificates/covering-design/covering-design-15-5-2-lower-13.yml). The [38-block example](example38.txt) comes from D. M. Gordon’s [La Jolla Covering Repository](https://doi.org/10.5281/zenodo.24119701) via [its Leaps in Bounds certificate](https://github.com/daniel-munro/leaps-in-bounds/blob/1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39/certificates/covering-design/covering-design-16-6-3-upper-38.yml). The site’s [search notes](https://github.com/daniel-munro/leaps-in-bounds/blob/1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39/notes/covering-design.md) discuss matching point links. See also [the related proof on 14 points](../covering-14-6-3/).

Manas Agarwal started and maintains the project. OpenAI Codex found the argument, wrote and ran the checks and prepared the note. The original code uses the MIT License. The note and original data are CC BY 4.0.
