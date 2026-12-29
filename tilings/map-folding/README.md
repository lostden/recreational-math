# Counting folds in pairs and fours

[Leaps in Bounds](https://leapsinbounds.org/contributors/lostden/) lists the [36 upper bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/981) as attested. The [38 lower bounds](https://github.com/daniel-munro/leaps-in-bounds/pull/996) passed its Lean verification. Both sets appear under constants with no bound in the registry’s literature.

For the lower bounds I used the known 3 × 6 count of 2,016,432. Fixing the bottom square leaves 112,024 rooted orders. The proof checks the 152 prefixes at depth nine and every completion count, then varies the orientation and width in Tessera868’s inequalities. On a [7 × 18 map](https://leapsinbounds.org/constants/map-folding-7-18/) this gives at least 178,321,326,144,192 stacks. [Lean proof](https://github.com/daniel-munro/leaps-in-bounds/blob/main/formal/LeapsInBounds/Proofs/MapFoldingSixSeed.lean).

**Manas Agarwal** with OpenAI Codex, 28 December 2026

[Three-page note](Manas-Agarwal-Map-folding.pdf) · [All 36 bounds](bounds.csv) · [Inputs](inputs.csv) · [Submission](https://github.com/daniel-munro/leaps-in-bounds/pull/981) · [Pinned proofs and checker](https://github.com/lostden/leaps-in-bounds/tree/143d8ba3aa7870c47b6411651efcaec151104d2e)

Take the last pile of a folded map with N squares. Move the bottom square to the top as often as needed to put a chosen square at level zero. Reversing the other levels pairs these rooted piles for N ≥ 3. The original count is therefore divisible by 2N.

When both sides are at least three and one is odd, choose the root on the middle row or column. Mark two more squares on the same line. Keep the pile in each pair where the first mark is lower, then reflect across that line. The marks stay put and the new pile is different. This gives a divisor of 4N.

I applied these rules at each stage of Ada Folio’s staircase estimates, using better one-row inputs for the odd heights. This gives 36 smaller upper bounds. For a 7 by 9 map, changing the strip count and then rounding only at the end would remove 126 from the revised estimate. Rounding at each step instead removes 8,034,802,374,240,716,809,603,521,366 from that same estimate.

| Rows | Widths | Improvements |
|---:|---|---:|
| 3 | 16–18 | 3 |
| 4 | 14, 15, 17, 18 | 4 |
| 5 | 11–18 | 8 |
| 6 | 9–18 | 10 |
| 7 | 8–18 | 11 |

The strip counts through 16 come from the formal work of Ada Folio, Deldor14 and weiwenlan. For widths 17 and 18 I used a one-column extension after transposing the strip. Both are intermediate estimates. Better counts for the strips themselves are known.

## Reproducing the calculations

Run `python check.py` with Python 3.10 or later. It checks the four stacks in the note and recomputes all 36 bounds using integers, starting from the earlier estimates in `inputs.csv`. The values in `bounds.csv` show the effect of the strip substitution alone, the result with intermediate rounds and the final bound. Open the CSV files as text to avoid rounding.

## Checking the proofs

The Leaps in Bounds evidence limit is 500 kB including imported proof files. These results were submitted as external self-attestations. The project’s [contributor page](https://leapsinbounds.org/contributors/lostden/) records its own review decisions.

At the pinned version of the fork, install the project dependencies and PyYAML, then run `python3 verify_cycles.py` from the repository root. Lean 4.36.0 builds the five new modules and `leanchecker` replays each one against its imports. The checker then tests the 36 statements and their axiom dependencies with definitions from the upstream checker. The earlier upstream proofs are dependencies of this check.

I used OpenAI Codex to develop the estimates, write the proofs, run the checks and prepare the note. The project’s formal sources carry their own MIT license and attribution.
