# Non-empty strips in a disk

[Two-page proof](Manas-Agarwal-Non-empty-strips.pdf) · [Pavel Valtr’s question in the DIMACS archive](https://archive.dimacs.rutgers.edu/OPU/geometry/geometry.html)

Manas Agarwal with OpenAI Codex

Place N² points at mutual distances at least 1/100 in the disk bounded by a circle of circumference N. Mark N² equally spaced vertices on the circle. How many lines through pairs of marked vertices come within distance 1/N of at least two of the points?

For integer N ≥ 2 I get two conclusions, counting unordered pairs of vertices.

| Distance | Number of nearby points | Lower bound on the number of lines |
| --- | ---: | ---: |
| 1/(2N) | At least two | N⁴ / 2,404 |
| 1/N | At least four | N⁴ / 9,608 |

For each direction a point chooses a fixed number of nearby parallel lines. This gives a known number of incidences. Two points far apart can select the same line only in a narrow interval of directions. Separation of the points then controls the sum of squared selection counts. The note gives a general bound for larger distances and multiplicities as well.

The proof is self-contained. Run `python check.py` with Python 3.10 or later for an optional numerical illustration. The program constructs the chords, tests the gaps for N from 3 to 14, and checks example counts on finite point sets. It is not needed for the proof.

This answers the question as worded in the archive. I do not know whether the argument or a stronger result has appeared elsewhere. OpenAI Codex helped find the proof, check the estimates and prepare the diagram, text and program. Code is MIT licensed. The note and diagram are CC BY 4.0.
