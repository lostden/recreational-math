# Ramsey upper bounds from four-vertex counts

Manas Agarwal with OpenAI Codex

I kept the denominator 10,000,000 in the edge inequalities of calderaprime’s calculation. A linear program combined the rows with additional squares obtained from moment matrices. Lean checks the integer combinations directly, so the proof does not depend on the optimizer.

The [60 certificates](https://github.com/daniel-munro/leaps-in-bounds/pull/995) cover 53 three-color cases and seven two-color cases. For [R(3,7,10)](https://leapsinbounds.org/constants/three-color-ramsey-3-7-10/), the upper bound fell from 42,622 to 42,621. For [R(10,10,10)](https://leapsinbounds.org/constants/three-color-ramsey-10-10-10/), it fell from 20,877,761,939 to 20,877,428,744. These improve the certified table from R(3,6) ≤ 18. Some published inputs give stronger numerical bounds.

The [project index](https://leapsinbounds.org/contributors/lostden/) counts 59 of the 60 results as new bounds. That includes my upper bound of 412,042 for [R(10,15)](https://leapsinbounds.org/constants/ramsey-10-15/), which has since been improved. The project lists [R(10,13)](https://leapsinbounds.org/constants/ramsey-10-13/) separately. [Lean proof and imports](https://github.com/daniel-munro/leaps-in-bounds/blob/main/formal/LeapsInBounds/Proofs/RamseyPreciseBounds.lean).
