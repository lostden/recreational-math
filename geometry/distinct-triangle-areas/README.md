# Different triangle areas in a fan

[Two-page proof](Manas-Agarwal-Distinct-triangle-areas.pdf) · [Eddie Grove’s 1990 question in the Geometry Junkyard](https://ics.uci.edu/~eppstein/junkyard/tri-diff-areas.html)

Manas Agarwal with OpenAI Codex

Every strictly convex polygon with n ≥ 5 vertices has a fan triangulation containing at least ⌈n/3⌉ distinct triangle areas. For n = 3 and n = 4 the sharp guarantee is one. The polygon may lie in any plane in space.

For each pair of sides, the points where they give equal areas lie on a line. Count possible apices on the two boundary arcs separately. Over all n fans there are at most n(n − 3) equal-area pairs. Counting multiplicities now gives ⌈(n − 1)/3⌉ different areas in at least one fan. When n is 1 modulo 3 and at least 7, equality in the arc count would force incompatible conditions on the areas of consecutive ears. That gives the extra one.

Here every vertex is an extreme point. Allowing arbitrary marked points along a side would change the problem. For example take a triangle with one side divided into equal segments. Every nondegenerate triangulation using all the marked points then has only one area.

The linear lower bound addresses the first question in the archive. It does not determine the largest possible guarantee or settle whether every triangulation of some polygon has three triangles of the same area. I have not established priority for this argument.

The proof is independent of the code. Run `python check.py` for exact arithmetic checks on 2,719 strictly convex polygons from a 4 by 4 grid and larger examples, including 108 points on a circle. The checks use only the Python standard library.

OpenAI Codex helped find and verify the proof and prepare the note, figure and script. Code is MIT licensed. The note and diagram are CC BY 4.0.
