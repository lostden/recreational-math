# Five ways to make 25

**Manas Agarwal, with OpenAI Codex** · [Jaap Scherphuis’s Tantrix page](https://www.jaapsch.net/puzzles/tantrix.htm) · [Proof and diagrams](loop-scores.pdf)

Use the 14 tiles in three colours. Count the longest loop of each colour and add the three lengths. Neil O’Rourke reached 25 with loops of lengths 12, 9 and 4. Could any arrangement beat that?

Scherphuis credits me, with help from OpenAI Codex, with proving the maximum is 25 and counting five solutions. Four are variations on O’Rourke’s. In the fifth the loops have lengths 9, 8 and 8.

Run `python three-loops.py` with Python 3.10 or later to reproduce the enumeration. It prints five classes, their loop lengths and the tile placements. I used OpenAI Codex for the proof, code, enumeration and checks.

The four-colour problem is separate. See [Rob Gardiner’s independent proof of 136](https://github.com/renidrag/tantrix-136-proof).
