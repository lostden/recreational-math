# Upper bounds for the Heilbronn triangle problem

**Manas Agarwal with OpenAI Codex · 28 December 2026**

[Leaps in Bounds credits all 55 improvements](https://leapsinbounds.org/contributors/lostden/). The [accepted Lean proofs](https://github.com/daniel-munro/leaps-in-bounds/pull/973) passed the [project’s verification](https://github.com/daniel-munro/leaps-in-bounds/pull/974).

[Three-page note with all 55 bounds](Manas-Agarwal-Heilbronn-bounds.pdf) · [Rational angle proof](HeilbronnRationalAngle.lean) · [Triangle bounds](HeilbronnRationalTriangle.lean) · [Square bounds](HeilbronnRationalSquare.lean) · [Parameters](parameters.csv) · [Arithmetic check](angleaudit.py)

Place *n* points in a triangle or a square. The goal is to make the smallest triangle determined by three of them as large as possible. Measure area relative to the container. The bounds here constrain what any configuration can achieve.

I get **55 strict improvements to the previous verified upper bounds at Leaps in Bounds**, for [triangles with 9 through 36 points](https://leapsinbounds.org/families/heilbronn-triangle/) and [squares with 10 through 36 points](https://leapsinbounds.org/families/heilbronn-square/). Each still has a gap between the upper bound and a known construction. These comparisons refer to [the repository at 6bef3fd](https://github.com/daniel-munro/leaps-in-bounds/tree/6bef3fd3f06d48b0b180154ece9d089ef0eed8c5).

| Container | Points | Previous upper bound | This bound |
| --- | ---: | ---: | ---: |
| Triangle | 9 | 10/103 | 697/7241 |
| Triangle | 10 | 10/121 | 154/1879 |
| Square | 10 | 2/23 | 92/1065 |
| Square | 36 | 2/121 | 124/7505 |

## The change in the proof

The geometric argument uses calderaprime’s existing weighted ear inequalities for the [triangle](https://github.com/daniel-munro/leaps-in-bounds/blob/6bef3fd3f06d48b0b180154ece9d089ef0eed8c5/formal/LeapsInBounds/Proofs/HeilbronnTriangleAffineBounds.lean) and [square](https://github.com/daniel-munro/leaps-in-bounds/blob/6bef3fd3f06d48b0b180154ece9d089ef0eed8c5/formal/LeapsInBounds/Proofs/HeilbronnSquareAffineBounds.lean). The new step is a rational estimate of the integral in those inequalities. One pair of degree-six polynomials works for every nonnegative parameter. Differentiating the rational function leaves a nonnegative remainder with numerator 23380387430400 times (1 − u) to the thirteenth power.

The parameters were optimized separately for each hull size. The proofs use rational substitutions, so the numerical optimizer does not affect their validity.

## Checks

Run `python3 angleaudit.py` with Python 3.10 or later. It uses only the standard library. This checks the polynomial identity and the arithmetic for all 1,141 hull sizes, including 122 that use the weighted test. The full proofs, including the geometric reduction, use Lean.

For a clean Lean 4.36.0 build, start from the linked Leaps in Bounds revision. Copy the three Lean files in this directory into its `formal/LeapsInBounds/Proofs/` directory, then run from `formal/` with its pinned version of Mathlib.

```sh
lake exe cache get
lake build LeapsInBounds.Proofs.HeilbronnRationalTriangle LeapsInBounds.Proofs.HeilbronnRationalSquare
```

Manas Agarwal maintains and submits the collection. OpenAI Codex derived the rational inequality, optimized the parameters, wrote the programs and Lean proofs, ran the checks and prepared the note. Original software is MIT licensed. The original note and parameter table are CC BY 4.0.
