# Disko with three replacement discs

[The Puzzle Museum's Disko puzzle](https://www.puzzlemuseum.com/month/picm13/2013-11-disko.htm) gives a contact number on each disc. I wanted to know if three replacements could satisfy all the numbers at once. Here is a solution for a **measured model**. The physical sizes of the missing discs and the historical arrangement are unknown.

The tray radius is 481.62 in the reference scale. The model allows the first 18 radii to differ by less than 1.92 units from the estimates in `measure`. In the reference layout, label the first four rows of pieces from left to right A–C, D–F, G–K and L–N. Label the right-hand stack O–R from top to bottom. S, T and U are replacements with 2, 2 and 3 contacts. All three can have radius **3.5% of the tray radius**.

Run `python check.py` here. The [certificate](check.py) supplies integer coordinates, radii and a list of 44 required contacts. The printed coordinates in the source approximate an exact solution. The following argument proves that all 44 equalities can hold simultaneously.

## Existence of an exact packing

One integer unit is $10^{-10}$ of a reference unit. Write $p$ for the 42 centre coordinates and the 18 adjustable radii. Keep the replacement radii fixed. For each required contact let

$$ F_{ij}(p)=(x_i-x_j)^2+(y_i-y_j)^2-(r_i+r_j)^2. $$

At the supplied point $p_0$, put $f=F(p_0)$ and $J=DF(p_0)$. The program constructs an integer matrix $W$ and a positive integer $d$ and checks $JW^T=dI$ entry by entry. Write $R=W^T/d$. Then

$$ F(p_0+Rz)=f+z+Q(Rz), $$

where $Q$ is the homogeneous quadratic part of $F$. Put $B=2\lVert f\rVert_\infty+1$. On the closed cube $\lVert z\rVert_\infty\le B$, absolute row sums of $R$ give $\lVert Rz\rVert_\infty\le h=82$. Each of the three squared terms in a component of $Q$ is at most $4h^2$ in absolute value.

The exact check $\lVert f\rVert_\infty+12h^2<B$ shows that $z\mapsto-f-Q(Rz)$ maps this cube into itself. Brouwer's fixed point theorem gives a zero of $F$ within the stated coordinate error. The checks for positive radii, the rim and the other 166 pairs allow for the full error box. In particular there are no unintended tangencies.

## A family of replacements

Keep the original 18 discs and U fixed. S can vary from 3% to 5% of the tray radius and T from 3% to 4%, independently. S touches H and P, while T touches A and R. Each pair of neighbours is itself tangent.

Place the centres of a tangent pair of radii $a,b$ at $(0,0)$ and $(D,0)$ with $D=a+b$. A disc of radius $r$ tangent to both has centre

$$ x=a+(a-b)r/D,\qquad y=\pm 2\sqrt{abr(D+r)}/D. $$

Stay on the original side of the line of centres. The squared speed as $r$ varies is $1+ab/[r(D+r)]$. Since $D<300$ and $r>14$, this is at most $1+300/56<64/9$. A radius change of size $t$ therefore enlarges the region swept out by at most $11t/3$, including the change in radius itself. The margins in the checker reserve this much room for each moving disc.
