# Why 39 blocks cannot cover all the triples of 14 points

**Manas Agarwal with OpenAI Codex**

[Leaps in Bounds](https://leapsinbounds.org/contributors/lostden/) [merged the three proofs](https://github.com/daniel-munro/leaps-in-bounds/pull/971) on 28 December 2026 and [recorded the verification of each certificate](https://github.com/daniel-munro/leaps-in-bounds/pull/972).

[Read the two-page proof](Manas-Agarwal-Covering-plane.pdf) · [Lean proof](CoveringDesignPlane.lean) · [Proof and three certificates in the project](https://github.com/lostden/leaps-in-bounds/commit/c9e408ac0f7eb12b69721b8878083fffca9ca958)

A covering design is a family of *k*-point blocks on *v* points that contains every *t*-point set in at least one block. The least possible number of blocks is written C(*v*, *k*, *t*).

| Quantity | Lower bound proved here | Lean theorem |
| --- | ---: | --- |
| [C(14,5,3)](https://leapsinbounds.org/constants/covering-design-14-5-3/) | 40 | `lower_14_5_3` |
| [C(15,6,4)](https://leapsinbounds.org/constants/covering-design-15-6-4/) | 100 | `lower_15_6_4` |
| [C(16,7,5)](https://leapsinbounds.org/constants/covering-design-16-7-5/) | 229 | `lower_16_7_5` |

With 39 blocks, some point occurs exactly 13 times. Delete it from the blocks containing it to get a projective plane of order three. Every one of the 26 other blocks repeats a triple on a line. This exhausts the budget of 26 repeats. Counting the repeats through each pair then forces all the triple excesses to be divisible by three, which is impossible. The other two bounds follow by counting incidences.

These are lower bounds. [Egor Demin](https://aixiv.online/abs/2611.02838) reports a separate candidate computational proof of the stronger statement C(14,5,3) = 43. The argument here is independent of that claim.

## Formal verification

The proof uses the covering-design statements and counting lemmas in [Daniel Munro’s Leaps in Bounds](https://github.com/daniel-munro/leaps-in-bounds) at commit `1f06c1258fc8d0a1d10221db0e7b02c38c1b9d39`. All three theorems compiled under Lean 4.36.0 and passed the project’s kernel replay and statement checks locally. To reproduce them with Lean and Mathlib installed, use the project with the three certificates.

```sh
git clone https://github.com/lostden/leaps-in-bounds.git
cd leaps-in-bounds
git checkout c9e408ac0f7eb12b69721b8878083fffca9ca958
cd formal
lake exe cache get
lake build LeapsInBounds.Proofs.CoveringDesignPlane
```

For replay, follow the [project’s verification instructions](https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/README.md#lean) from the repository root with the three certificate IDs `covering-design-14-5-3-lower-40`, `covering-design-15-6-4-lower-100` and `covering-design-16-7-5-lower-229`.

OpenAI Codex found and formalized the argument, ran the checks and prepared the note for Manas Agarwal. The original proof code is MIT licensed and the note is CC BY 4.0.
