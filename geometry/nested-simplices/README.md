# Nested simplices at a fixed volume ratio

[Five-page note](Manas-Agarwal-Nested-simplices.pdf) · [Stan Wagon’s Problem 834](https://stanwagon.com/potw/spring97/p834.html) · [Exact checks](check.py)

Manas Agarwal with OpenAI Codex

How much longer can the edges of an inner tetrahedron be in total, if it occupies a prescribed fraction *t* of the outer volume?

The sharp supremum of the ratio of edge sums is **(4 − t)/3**. At half volume it is 7/6. The same formula holds for total face measure in codimension two in every dimension at least three.

The [background to Browkin’s question](https://mathoverflow.net/questions/83696/one-tetrahedron-inside-another-tetrahedron) and [Linderholm’s general theorem](https://doi.org/10.1007/BF00147532) cover the unrestricted situation. This note studies the additional volume constraint. I have not established priority for these refinements.

## Total edge length in arbitrary dimension

Write *m* for the number of vertices, *h* for ⌊*m*/2⌋ and *wᵢ* = *m* + 1 − 2*i* for 2 ≤ *i* ≤ *h*. For 0 < *t* ≤ 1 choose 0 < λ ≤ *w₂* so that the product of min(1, λ/*wᵢ*) equals *t*. The sharp supremum is

**1 + Σ max(0, wᵢ − λ) / (m − 1)**.

The proof reduces the edge sum to differences of projected vertices. The barycentric matrix controls the product of selected projected coordinates. A nearly collinear family realizes the limiting value. Dimension five already gives a change of formula at *t* = 1/3.

## Verification

The proof is self-contained. Run `python check.py` with Python 3.10 or later for the optional arithmetic tests. The script exhausts all four-row probability matrices with entries in {0, 1/2, 1} and all nonempty indicator sets of size at most two, then checks 21,114 more indicator cases in dimensions four through nine. It checks 630 sharp edge-sum limits and 56 face-sum examples. It uses only the standard library and does all comparisons with integers.

OpenAI Codex helped develop the proof, check it, and prepare the text, figure and verifier. The code is MIT licensed. The note and diagram are CC BY 4.0.
