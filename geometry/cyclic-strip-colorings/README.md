# How narrow should the strips be?

[Six-page note, including the proof](Manas-Agarwal-Cyclic-strip-colorings.pdf) · [The Open Problems Project, problem 58](https://topp.openproblem.net/p58) · [Aichholzer and Perz, EuroCG 2019](https://publications.ist.tugraz.at/files/publications/geometry/ap-tcep-19.pdf)

Manas Agarwal with OpenAI Codex

[The Open Problems Project](https://topp.openproblem.net/p58) cites this preprint under Partial and Related Results. The entry credits the strip criterion and the six-color result, which builds on the hexagonal coloring of Aichholzer and Perz. [See the accepted update and verification report.](https://github.com/edemaine/topp/pull/110)

Ron Graham asked whether, for each triangle, one can color the plane with three colors so that no congruent copy has all three vertices the same color. This is a partial result. The general problem remains open.

Give the strip $iw\le y<(i+1)w$ color $i\bmod k$. For a nonobtuse triangle with sides $1\ge b\ge c$ and $k\ge 3$, the note gives an exact criterion for the existence of a suitable width. For sides $1,1,c$ and three colors the answer is particularly simple.

$$
1/c^2\in [1,13]\cup[14,22]\cup[30,31].
$$

For instance, $c=1/5$ fails for every width while $c=1/\sqrt{31}$ works. As another consequence, every nonobtuse triangle with $1/10\le c^2\le 3/19$ admits a three-coloring. In this last range the second side need not equal the longest.

The last page gives widths that work for entire rectangles in the two side parameters, including some obtuse triangles. Together with Theorem 2.5 of Aichholzer and Perz this gives a six-coloring for every triangle with $c\ge 0.05862$. The use of that theorem is confined to $b\le 0.992076$.

## Checks

Use Python 3.10 or later with assertions enabled. Both scripts use the standard library.

```sh
python stripe.py
python ellipse.py
```

[The first script](stripe.py) compares the interval endpoints as rational numbers. For the last page it checks every corner of each of the 16 rectangles. Separate concavity in the two squared lengths extends those inequalities to the interior. Call `list(choices(k, B, C))` for the index and the two **squared** widths bounding each interval, with rational squared sides `B` and `C`. The output gives all good widths when $c<1/(k-1)$ and at least one otherwise.

[The second script](ellipse.py) uses a separate geometric criterion. With the apex at the origin, let $u,v$ be the perpendicular projections of the other vertices in units of the strip width. Write $B=b^2$, $C=c^2$, $d=(1+B-C)/2$ and $L=1/w^2$. Inverting the Gram matrix of the two vectors gives the full set of projections as the ellipse

$$
Bu^2-2duv+v^2=(B-d^2)L.
$$

The pair can give a monochromatic triangle after a translation exactly when it is in an open hexagon centered at $(ik,jk)$ with relative coordinates $(x,y)$ satisfying $|x|,|y|,|x-y|<1$. The script bounds the candidate centers by the three projection lengths. It finds the extrema of the quadratic on each closed hexagon using the vertices, any minima along edges and the origin when present. Intersection with the open hexagon requires the target value to be strictly between the extrema. Equality only at a supporting boundary does not suffice.

The script reports 144 checks of the widths on the last page, 3,255 isosceles checks and 3,546 further comparisons, including 2,250 that admit the triangle. Each comparison includes every rotation for its particular input. The general claims rest on the proof.

I used OpenAI Codex as co-contributor to develop the mathematics, prepare the note and write and run the checks. This preprint has not undergone journal peer review. Text and diagrams are CC BY 4.0. Code is MIT licensed.
