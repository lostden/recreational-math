# When two tiles have no common figure

Can the same nonempty finite set of grid cells be tiled once with copies of A and again with copies of B? Each tiling may translate, rotate and reflect its tile. The two tilings need only agree on **which cells they cover**. Holes and disconnected components are allowed.

For all **1,408 pairs** in [the table](pairs.csv), the answer is no. These results were checked locally and are separate from the isolated-pair rectangle results. I make no claim that each entry is new. The question comes from [Giovanni Resta's polyomino tables](https://www.iread.it/Poly/index_it.php) and [George Sicherman's addendum](https://www.sicherman.net/ncomresta/addendum.html).

## The first occupied cell

Suppose a finite solution exists. For the integers $a,b$ in its row of the table, with $b>0$, order the cells lexicographically by $(ax+by,x)$. The second component breaks ties, so there is a unique first cell. Translate it to $(0,0)$. No copy of either tile may contain a cell earlier than the origin.

For the given radius $r$ consider the window

$$ W = \{(x,y)\in\mathbb Z^2 : \max(|x|,|y|)\le r,\quad (ax+by,x)\ge_{\rm lex}(0,0)\}. $$

The two layers must cover the origin, and every cell in $W$ must have the same occupancy in both layers. A copy **may extend beyond the window**. Restricting the matching test to this window gives a necessary condition on *every* possible solution, however large. Proving that the window fails suffices to rule out the pair.

## Checking the two kinds of proof

* **1,055 depth-first searches.** [quickcheck.py](quickcheck.py) starts at the origin and branches on placements. Whenever the two partial layers differ on a tested cell, any completion must cover that cell in the missing layer. Try every legal copy that does so without overlap. Each step adds at least one covered cell in the window to one layer. The search therefore terminates. Each listed search exhausts its branches without finding matching layers. The recorded node count is a reproducibility check.
* **353 reverse unit propagation proofs.** [drup.py](drup.py) independently builds a Boolean formula. One variable per tested cell records shared occupancy. Each layer has its own placement variables. Selected placements imply occupancy, an occupied cell must be covered, and a sequential constraint allows at most one cover per layer at each tested cell. The origin is occupied. It is safe to ignore overlaps outside the window in this encoding, since that only relaxes the test. For each clause in [proofs.zip](proofs.zip), assume its negation and propagate forced literals. A contradiction implies the clause, so it can be added. The last clause is empty, proving the formula inconsistent.

The [tile file](shapes.txt) fixes the geometry. Each line starts with a label whose first digit gives the number of cells. Read the remaining string in pairs of decimal digits $xy$. For example, `4Q 00011011` gives $(0,0),(0,1),(1,0),(1,1)$. Use the coordinates to identify a tile if a catalogue uses a different name.

## Reproduce

Use Python 3.10 or newer from this directory. No external solver is needed. The default checks one example of each method. The last command checks the whole collection.

```sh
python check.py
python check.py --pair 6AB 5X
python check.py --all --jobs 4
```
