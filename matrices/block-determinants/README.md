# A gap below the block maximum for sign matrices

[Five-page proof](Manas-Agarwal-Block-determinants.pdf) · [24 bounds](block-bounds.csv) · [Lean files](lean/) · [Submission to Leaps in Bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/983)

Manas Agarwal with OpenAI Codex

For order 23 the argument gives $|\det M|\le 2^{22}\cdot710800969$. For orders 23, 27, 31, …, 119 with the exception of 91, let $U$ be the maximum of the balanced block determinants of order $n$. Then every sign matrix of this order satisfies

$$|\det M|^2\le \frac{n^3}{n^3+8}\,U.$$

The first step uses two rows of a positive definite matrix with diagonal $n$. Outside the block pattern, either duplicate one row profile or use a recursive extension of a matrix one order smaller. In either case the determinant goes up by a factor of at least $1+8/n^3$. In block form, balancing or merging two parts leads to a short list of partitions. Examining the last move gives a gap below the maximum. An integral determinant cannot have square equal to $U$ in the 24 cases here. At order 91 the maximum is a square, which explains the omission.

The starting point is Ehlich's block argument, described in the [survey by Browne, Egan, Hegarty and Ó Catháin](https://arxiv.org/abs/2104.06756). [Ali Uyar's preprint of December 12, 2026](https://doi.org/10.5281/zenodo.25122096) is the source for the one-row ratio (Lemma 1) and the inverse quadratic form estimate with the 16/n term (Lemma 2). Uyar reports stronger bounds and the exact answer at order 23. My contribution here is a fully formal proof of the displayed bounds. The comparison is with the previous entries on Leaps in Bounds. The project [merged all 24 certificates](https://github.com/daniel-munro/leaps-in-bounds/pull/983).

## Verification

Run `python integers.py` in this directory with Python 3.10 or later. It checks the integer table, enumerating every possible number of positive parts, testing slopes and applying divisibility by $2^{n-1}$. The proof that these checks suffice is in the note and in Lean.

The 13 files here are copies from [this specific checkout with dependencies](https://github.com/lostden/leaps-in-bounds/tree/778c4e4419da97a4572579481e73636a6ca3f0d5). From its `formal/` directory run `lake exe cache get` followed by `lake build LeapsInBounds.Proofs.ThirdBounds`. The repository's separate Lean 4.36 kernel replay passed for all 24 statements. The argument uses the existing sign normalization and determinant divisibility results in the project.

I used OpenAI Codex as co-contributor for the quantitative argument, formal proofs, arithmetic checks and note. The code is MIT licensed and the note is CC BY 4.0.
