# A gap in the Ehlich–Wojtas bound

[Four-page proof](Manas-Agarwal-Even-determinants.pdf) · [Exact integers](even-bounds.csv) · [Lean proofs](lean) · [Certificates with dependencies](https://github.com/lostden/leaps-in-bounds/commit/352550cf279d49f22a758a33ecb13cf938001033)

Manas Agarwal with OpenAI Codex

Let M be a square matrix of signs of order n. Suppose n ≥ 34, n ≡ 2 modulo 4, and 2n − 2 cannot be written as a sum of two squares. Then

$$|\det M|^2 \leq 4n(n-2)^{n-1}.$$

The usual bound for the squared determinant is (2n − 2)² times (n − 2) raised to the power n − 2. The theorem replaces (2n − 2)² with (2n − 2)² − 4. For instance, at order 106 the coefficient of 104⁵² in the bound on the absolute determinant drops from 210 to √44096.

If the two row parity classes have different sizes, the standard block argument already gives the improvement. When the classes have equal size, count triangles of negative sign and compare the second and third moments of the shifted Gram matrix. The same argument applies at every order satisfying the hypotheses.

The table covers 34, 58, 70, 78, 94 and 106. Bryan Sanchez reports stronger numerical bounds for the first five of those orders in [Table 1 of his preprint](https://www.alphaxiv.org/abs/2612.hadamard-maxdet-algebraic-spectral). The aim here is a uniform theorem with a formal proof. The table compares it with the previous certified upper bounds in Leaps in Bounds.

## Verification

Run `python integers.py` for the six checks of the two-square condition and rounding to a multiple of 2ⁿ⁻¹. This part uses integer arithmetic only.

The eight files in `lean/` prove the matrix theorem and the resulting integer bounds. They import pinetail-a’s Fischer, spectral and divisibility results and a lemma from my earlier work on odd orders. To run the full proof, use [this checkout](https://github.com/lostden/leaps-in-bounds/tree/352550cf279d49f22a758a33ecb13cf938001033). In `formal/` run `lake exe cache get` and then `lake build LeapsInBounds.Proofs.EvenDetBounds`. The repository kernel check passed for all six statements using Lean 4.36.0.

I used OpenAI Codex to derive the estimates, write the proofs, run the checks and prepare the note. The code is MIT licensed. The note is CC BY 4.0.
