MATH MAGIC  |  VERIFICATION MATERIAL
Submitted by Manas Agarwal. OpenAI Codex assisted with proofs, programming and checks.
The accompanying paper describes the mathematical arguments. No external packages
or network access are needed. Use normal Python 3.10+ with assertions enabled
and Node.js 18+. The individual checks are independent unless specified below.

June 2003 | https://erich-friedman.github.io/mathmagic/0603.html
  python theorem.py             tests the construction on 86 base/divisor pairs
  node verify.cjs --witnesses   checks 31 grids from results.json
  node verify.cjs               also reproduces the 31 maximum searches
  node two.cjs                  80 widths from 11 through 90
  node three.cjs                890 widths from 11 through 900
Add --show to either of the last two commands for all row strings.
The count of 1,001 refers to dimensions checked, including previously known ones.

July 2014 | https://erich-friedman.github.io/mathmagic/0714.html
  Friedman credits the counterexample f(133) >= 21 and optimality of the
  listed f values through side 29. Here f is the largest possible side
  length of the smallest cube in a dissection. The additional bounds are
  f(31) <= 4, f(37) <= 5, f(41) >= 5, f(71) >= 7, f(97) >= 10, f(137) >= 9,
  f(223) >= 20, f(263) >= 18, f(359) >= 30, f(373) >= 21 and f(409) >= 24.
  The 177-piece construction at side 17 is in our files. The current table
  lists Herbert Helling's smaller count of 139 for that side.
  python boxes.py               checks every packing by pairwise disjointness and volume
  python slices.py              proves the ten exclusion thresholds in the paper

June 2011 | https://erich-friedman.github.io/mathmagic/0611.html
  python verify_grids.py        mixed 3/7, rows 2187 and 15625, twelve powers of two
  python extra.py               two further values, requires verify_grids.py
  python sevens.py              bound on the all-sevens puzzle (not an impossibility proof)

May 2020 | https://erich-friedman.github.io/mathmagic/0520.html
  python pairs.py               full finite search, including point contacts
  python triples.py 2           constructs and verifies the 10,12,15 example
  python triples.py 2 --csv example.csv  also exports coordinates
Replace 2 with any positive integer of reasonable size. Output grows cubically.
The generator numbers groups from zero internally. CSV labels add one.

The file all-grids.csv contains all 1,001 dimensions with exact row strings.
