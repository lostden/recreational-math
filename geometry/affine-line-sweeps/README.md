# Which line did it cross?

[Three-page note](Manas-Agarwal-Affine-line-sweeps.pdf) · [Exact bounds](upper.csv) · [Proofs](lean/) · [Accepted submission](https://github.com/daniel-munro/leaps-in-bounds/pull/989) · [Verification](https://github.com/daniel-munro/leaps-in-bounds/pull/990)

Manas Agarwal with OpenAI Codex

For $n\ge 2$ affine lines, put $m=\binom n2$. Including parallel pairs and multiple crossings, the number of types is at most

$$ \frac{2^m m!}{\prod_{i=1}^{n-1} i!}. $$

In a sweep, store only the smaller label of each crossing pair, a bit for the presence of parallels and the boundaries of the groups of simultaneous crossings. The reason the missing partners can be recovered is that a first disagreement would reverse two other lines that already have a fixed order. The note illustrates the argument with four lines, three of them concurrent and two parallel.

The figures for [10](https://leapsinbounds.org/constants/affine-line-arrangements-10/), [11](https://leapsinbounds.org/constants/affine-line-arrangements-11/) and [12 lines](https://leapsinbounds.org/constants/affine-line-arrangements-12/) are upper bounds verified in Lean. The [family notes](https://github.com/daniel-munro/leaps-in-bounds/blob/main/notes/affine-line-arrangements.md) discuss much smaller estimates.

## Checks

Run `python count.py` to verify the worked example, evaluate the three integers by two methods and compare them with the earlier table. The five new modules in [lean/](lean/) are copied from [the pinned checkout with its dependencies](https://github.com/lostden/leaps-in-bounds/tree/5972a8ecf0e0fc563ceed9a604046c04950b72e4). In its `formal/` directory run `lake exe cache get` followed by `lake build LeapsInBounds.Proofs.AffineSweepBound`. The independent project kernel replay also passed for all three statements.

I used Deldor14’s [earlier affine sweep proof](https://github.com/daniel-munro/leaps-in-bounds/blob/main/formal/LeapsInBounds/Proofs/AffineLineSweep.lean) for the graph model and the equivalence of arrangements with the same sweep data. OpenAI Codex was my co-contributor for the encoding, formal proofs, checks and drawings. The note is CC BY 4.0 and code is MIT licensed.
