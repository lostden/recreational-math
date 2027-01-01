# How many vertex-centroid moves are enough?

[Eight-page note](Manas-Agarwal-Vertex-centroid-moves.pdf) · [The Open Problems Project, problem 60](https://topp.openproblem.net/p60) · [Yongjie Guan’s preprint, October revision](https://arxiv.org/abs/2607.22981v3)

Manas Agarwal with OpenAI Codex

[The Open Problems Project](https://topp.openproblem.net/p60) cites this preprint for the local move bound, an explicit radius and a path-following bound. The entry credits Yongjie Guan with solving the original problem. [See the accepted update and verification report.](https://github.com/edemaine/topp/pull/111)

One vertex moves at a time along the line from the average of the other vertices through the vertex itself. The multiplier about that average is positive. The question on the original problem page is answered by Guan. This is a quantitative follow-up for the arithmetic centroid, with both inward and outward moves allowed.

## Results of the note

* **Local move count.** For $n$ labeled points affinely spanning $\mathbb R^d$ with $d\ge 2$, every sufficiently close target is reachable in at most $dn+d$ positive moves within any prescribed open neighborhood of the source. For polygons this is $2n+2$. Proposition 10 of Guan's October 2026 preprint gives $3dn$. Proposition 11 gives a dimension lower bound of $dn$ for almost every prescribed target.
* **An effective radius.** Pages 4 and 5 give a contraction argument with computable constants. Page 7 bounds the move count for following a path in terms of its length, clearance, and bounds on the configuration and a centered determinant. The constants are conservative. This is not a claim that $dn+d$ moves suffice for a distant target.
* **Two sharp exponents.** Charge a move of multiplier $\lambda$ a cost $|\lambda-1|$. At a fixed source, the radius of the largest guaranteed ball at small total cost $u$ has order $u^3$ if some nonzero homogeneous quadratic form vanishes at every centered point, and order $u^2$ otherwise. In the plane the first case means that the points lie in the union of two lines through their centroid. The upper estimates allow arbitrarily many moves.
* **An example.** Move the top right corner of the square with vertices $(\pm1,\pm1)$ half a unit to the left and restore the other corners. The ten-move solution on page 8 remains strictly convex throughout. Reversing it regularizes that trapezoid.

## Checking the calculations

Use Python 3.10 or later with assertions enabled. Both programs use only rational arithmetic and the standard library.

```sh
python steer.py
python example.py
```

[steer.py](steer.py) builds the conjugated generators and the limiting matrix independently. It checks the absolute determinant formula, the ranks, the dimension of the space of vanishing quadratic forms, the reserved-column basis, the number of moves and the exact endpoint derivatives. The last check uses a separate implementation of the moves on the points. The 21 examples in dimensions 2 through 5 include repeated points and points at the centroid. They illustrate the proof and test its formulas.

[example.py](example.py) certifies the example with exact inequalities. The endpoint change is multi-affine in eight corrections. In the box of radius $10^{-5}$ about the listed controls, the inverse-Jacobian iteration has initial correction below $10^{-7}$ and Lipschitz constant below $1/100$. The certificate also checks 11,264 signed determinants, accounting for 256 corners of the parameter box, 11 positions and four turns. For any one parameter, the position matrix changes by rank at most one. Each signed turn is therefore affine in that parameter, so vertex bounds extend to the whole box.

The text and drawings are CC BY 4.0. Code is MIT licensed. I used OpenAI Codex as co-contributor on the mathematical development, implementation, verification, writing and diagrams. This preprint has not undergone journal peer review.
