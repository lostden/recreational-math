# Twelve upper bounds for maximal determinants

[Three-page proof](Manas-Agarwal-Determinant-bounds.pdf) · [Exact integer table](bounds.csv) · [Lean proofs](lean) · [Leaps in Bounds certificates](https://github.com/lostden/leaps-in-bounds/commit/76a9c269391d3c051e113f3c2f2ef96be29541d4)

Manas Agarwal with OpenAI Codex

Leaps in Bounds [accepted all 12 proofs](https://github.com/daniel-munro/leaps-in-bounds/pull/975) and [recorded their verification](https://github.com/daniel-munro/leaps-in-bounds/pull/976) on 28 December 2026. See [the bound at order 65](https://leapsinbounds.org/constants/hadamard-maxdet-65/) and [Manas Agarwal’s contributor page](https://leapsinbounds.org/contributors/lostden/).

How large can the absolute determinant of an n by n matrix of signs be? The Barba bound for odd n is √(2n − 1) times (n − 1) raised to (n − 1)/2. Equality requires 2n − 1 to be a square. The argument here forces a quantitative gap for orders 65, 69, 73, 77, 81, 89, 93, 97, 101, 105, 109 and 117. These are upper bounds. The exact maximum in each case is a separate question.

After switching signs, subtract (n − 1)I + J from the two Gram matrices. I call a row or column regular if its error vector is zero. Differences of regular columns are perpendicular to each error row. Projecting away those differences forces enough error to increase the sum of squared eigenvalues. This improves the input to the [spectral product inequality formalized by pinetail-a](https://github.com/daniel-munro/leaps-in-bounds/blob/ccfcb2bb/formal/LeapsInBounds/Proofs/HadamardMaxdetUpper.lean).

## Verification

Run `python check.py` here with Python 3.10 or later. It enumerates possible counts of irregular rows and columns and verifies each final rounding inequality by integer arithmetic. The table records the earlier upper bounds in the Leaps in Bounds repository. Run `python parameters.py` to see how the rational parameters were chosen.

The six files in `lean/` are the formal proof. They were checked with Lean 4.36.0. Find the proof files and their dependencies in [this checkout](https://github.com/lostden/leaps-in-bounds/tree/76a9c269391d3c051e113f3c2f2ef96be29541d4). In its `formal` directory run `lake exe cache get` followed by `lake build LeapsInBounds.Proofs.HadamardGapBounds`. The repository kernel check returned zero errors for the twelve certificates. No change to the statements or proof checker was needed.

I used OpenAI Codex to find the projection argument, select parameters, write the proofs and run the checks. The code is MIT licensed. The note is CC BY 4.0.
