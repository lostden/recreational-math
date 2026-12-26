# How can an odd number of pieces make a symmetric solid?

![CF6, a solid tiled by 63 G pentacubes of the same handedness](../../assets/cf6.png)

Every colour change along a shared face marks a new piece. Colours repeat on pieces that do not share a face. The shape of the **union** has the symmetries in the table. The individual tile boundaries need not have those symmetries.

| Label | Pieces | Unit cubes | Symmetries | Enclosed empty cells |
| --- | ---: | ---: | ---: | ---: |
| CF6 | 63 G | 315 | 12 | 20 |
| BBC2 | 63 G | 315 | 16 | 32 |
| 4Q5X | 301 | 1,357 | 48 | 0 |
| QX | 12 Q + 57 X | 333 | 48 | 14 |
| GX | 82 G + 9 X | 455 | 48 | 12 |
| QX-2 | 248 Q + 161 X | 1,797 | 48 | 0 |

G and X are pentacubes. Q is a square tetracube. CF6 and BBC2 use only one handedness of G. In CF6 any permutation of the three coordinates preserves the shape, as does simultaneous negation. This gives $3!\cdot 2=12$ symmetries. The checker tests all 48 signed permutations.

* [Two oddities made entirely of G pentacubes](two-g-oddities.pdf) covers the first three rows. See [coordinates](symmetry-coordinates.csv) and [checker](symmetry-checks.py).
* [Two pair oddities and some impossible tilings](pair-oddities-and-tilings.pdf) covers the last three rows and the planar exclusions. See [coordinates](cube-coordinates.csv) and [checker](tiling-checks.py).

Run both checks in this directory with `python symmetry-checks.py` and `python tiling-checks.py`. Each CSV row describes one unit cube. Group by figure and tile to reconstruct the pieces. [The renderer](../../assets/Pentacubes.cs) uses those same CF6 coordinates. To regenerate the two graphics on Windows, run [render.ps1](../../assets/render.ps1) in PowerShell 7.4 or later.

George Sicherman lists the [CF6 construction](https://sicherman.net/c5odd/c5cf6odd.html) and [G + X construction](https://sicherman.net/c5odd2/index.html). Related questions include [mixed tetracube and pentacube oddities](https://sicherman.net/c45odd2/index.html) and [isolated pentomino pairs in L shapes](https://sicherman.net/n5l2iso/index.html).
