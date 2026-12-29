# Covering the triples of 14 points with sets of six

Leaps in Bounds cites this note for [C(14,6,3) ≥ 25](https://leapsinbounds.org/constants/covering-design-14-6-3/), [C(15,7,4) ≥ 54](https://leapsinbounds.org/constants/covering-design-15-7-4/) and [C(16,8,5) ≥ 108](https://leapsinbounds.org/constants/covering-design-16-8-5/). The existing 25-block construction closes the first case.

**Manas Agarwal with OpenAI Codex · 28 December 2026**

[Read the four-page note](Manas-Agarwal-Covering-14-6-3.pdf) · [Run the standalone proof](cover1463.cpp) · [Compare the two checks](#second-check)

I get **C(14,6,3) = 25** by a finite computer-assisted proof. This is a proposed result with two implementations available for review. The construction with 25 blocks was already known. The new step here is excluding 24.

| Quantity | Previously listed lower bound | Bound in the note |
| --- | ---: | ---: |
| [C(14,6,3)](https://leapsinbounds.org/constants/covering-design-14-6-3/) | 24 | 25, equal to the known upper bound |
| [C(15,7,4)](https://leapsinbounds.org/constants/covering-design-15-7-4/) | 52 | 54 |
| [C(16,8,5)](https://leapsinbounds.org/constants/covering-design-16-8-5/) | 104 | 108 |

The last two follow by point deletion. They remain lower bounds.

## Standalone check

Use a C++17 compiler. The program has no input files, solver or external library requirements.

```sh
c++ -std=c++17 -O3 cover1463.cpp -o cover1463
./cover1463 > check.txt
diff -u main-output.txt check.txt
```

On Windows, run the corresponding `.exe` files and compare text ignoring line endings. The program checks all 364 triples in the known construction. It then generates the [catalogue of links](links.txt) and rules out every possible link at a tight point. The counts in [the first transcript](main-output.txt) are reproducible with no random choices.

A point is tight if it appears in ten blocks. There must be at least ten such points. With one tight point fixed, its ten blocks reduce to a collection of five-element rows covering every pair on the remaining 13 points. There are 30 types of these links. For a second tight point, match every common row and every compatible bijection of the other points. Two choices must agree on **all** their common blocks. A choice with no match at five other points is impossible, since at most four points can be non-tight. Repeating this test reduces the eligible types from 30 to 13, then to 5, then to zero.

## Second check

Use C++17 and Python 3.10 or later with its standard library.

```sh
c++ -std=c++17 -O3 tripartite.cpp -o tripartite
./tripartite > other.log
diff -u links.txt other.log
python3 cliques.py other.log > independent.txt
diff -u second-output.txt independent.txt
```

[The second enumeration](tripartite.cpp) begins with a partition into three groups of four. It covers the cross-group pairs with seven further rows. The two enumerations reduce 696 and 780 labeled lists respectively to the same 30 types. Each line of `links.txt` lists 13 point supports. Bit *j* of an integer is set if the point is in row *j*, starting at bit zero. The least sorted list over all choices of the two marked light points and allowed row orders names the type.

[The Python program](cliques.py) constructs the choices afresh by grouping membership strings. It retains all 30 types when moving from one center to the next. It checks simultaneous agreement among enough neighbors, then counts triples in each resulting family. The [second transcript](second-output.txt) gives 1,258,437 initial choices and 16 simultaneous matches. Each match uses all 24 blocks and leaves two triples uncovered. These are counts in the specified labeling, not counts of isomorphism classes of near covers.

## Sources and credit

The table of [Gordon, Kuperberg and Patashnik (1995)](https://arxiv.org/abs/math/9502238) records the upper bound. The 25 blocks are from D. M. Gordon’s [La Jolla Covering Repository](https://doi.org/10.5281/zenodo.24119701), transcribed from [the Leaps in Bounds certificate](https://github.com/daniel-munro/leaps-in-bounds/blob/1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39/certificates/covering-design/covering-design-14-6-3-upper-25.yml). The initial counting argument is also in [the proof of the lower bound of 24](https://github.com/daniel-munro/leaps-in-bounds/blob/1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39/formal/LeapsInBounds/Proofs/CoveringDesignTight.lean) contributed by edwares. The site’s [search notes](https://github.com/daniel-munro/leaps-in-bounds/blob/1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39/notes/covering-design.md) discuss matching point links.

Manas Agarwal initiated this project. OpenAI Codex developed the argument, wrote and ran both checks and prepared the note. Both implementations check the same mathematics. Independent human review is welcome. Original code is MIT licensed. The note and original data are available under CC BY 4.0.
