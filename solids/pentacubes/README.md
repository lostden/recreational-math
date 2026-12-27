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

## George Sicherman's listings

The first 63-piece solid covers [CF6](https://sicherman.net/c5odd/c5cf6odd.html) and [H12](https://sicherman.net/c5odd/c5h12odd.html). The second covers [BBC2](https://sicherman.net/c5odd/c5kodd.html), [AE8](https://sicherman.net/c5odd/c5ae8odd.html), [BFF8](https://sicherman.net/c5odd/c5bff8odd.html), [EF6](https://sicherman.net/c5odd/c5fodd.html) and [EEE6](https://sicherman.net/c5odd/c5eee6odd.html).

Sicherman also credits [4Q + 5X](https://sicherman.net/c45odd2/) and [G + X](https://sicherman.net/c5odd2/). The first table gives the QX figure's volume of 333 unit cubes. The second table gives the GX figure's count of 91 pentacubes.

## Planar tilings in the same note

Page 4 of [Two pair oddities and some impossible tilings](pair-oddities-and-tilings.pdf) shows why three hexominoes cannot be combined with isolated trominoes on either [rectangles](https://sicherman.net/n3iso-6rect2/index.html) or [L-shaped boards](https://sicherman.net/n3iso6l/index.html). George Sicherman credits the three exclusions on each page. Run `python tiling-checks.py` to replay all six cases.

The [isolated pentomino pairs in L shapes](https://sicherman.net/n5l2iso/index.html) question on pages 5–6 is separate. The [pentomino rectangle results](../../tilings/isolated-pentominoes/) have their own note and checks.
