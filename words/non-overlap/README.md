# How many binary words can avoid overlapping?

[Four-page note](Manas-Agarwal-Non-overlapping-words.pdf) · [Six bounds](bounds.csv) · [Lean proofs](lean/) · [Leaps in Bounds submission](https://github.com/daniel-munro/leaps-in-bounds/pull/984)

Manas Agarwal with OpenAI Codex

A nonempty proper prefix of a word cannot be a suffix of any word in the set, even the same one. At length 35 the earlier verified upper bound was 306,044,776. The calculation here puts it at 291,408,279. These are upper bounds. The exact maximum is still unknown.

## Proof

I started with Section 3 of [Blackburn's first version](https://arxiv.org/abs/2611.21913v1) and the earlier Lean work by pinetail-a in Leaps in Bounds. In the argument for Lemma 11, the ends of the first diagonal past degree $n$ get used just once. Keeping the unused copies together with the mass strictly beyond the next diagonal gives, for binary codes with $n\ge 30$,

$$ (2+\rho)m\rho^n\le 2(2\rho-1), $$

where $m$ is at least the size of the code and $\rho$ is Blackburn's normalized root. Tangents give an explicit rational upper bound for each length. Blackburn's [third version](https://arxiv.org/abs/2611.21913v3) gives a stronger asymptotic result.

## Checks

Run `python bounds.py` in this directory for all six rational evaluations. The script needs only the standard library. The integer part of each positive fraction is exact. Decimals in the output show the percentage reduction and the fractional part for comparison.

For the structural proof and exact integer statements, use [the pinned checkout](https://github.com/lostden/leaps-in-bounds/tree/c208ec7f15ad89c824bc248ae536c350a50a56df). In `formal/` run `lake exe cache get` and `lake build LeapsInBounds.Proofs.NonOverlappingTailBounds`. All six theorems also passed the project's separate Lean kernel replay locally. The five files in [lean/](lean/) come from that checkout. They import its earlier decomposition and Blackburn proofs, with applicable [MIT notice](lean/LICENSE).

I used OpenAI Codex as co-contributor to find the refinement, write and check the Lean proofs, run the arithmetic and prepare the note. The note is CC BY 4.0 and the code is MIT licensed.
