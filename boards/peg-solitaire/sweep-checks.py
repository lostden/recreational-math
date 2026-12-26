"""The central game and finishing sweeps on the 9 by 9 peg solitaire board.
Submitted by Manas Agarwal. OpenAI Codex developed the arguments and
searches, generated the paths and wrote and ran the checks.
Use Python 3.10 or later. No downloads or external packages are needed.
George Bell's question and Alain Maye's starting point for the short game:
https://www.gibell.net/pegsolitaire/9x9/9x9index.html

In short_game, every word gives all successive locations of one peg
during one move, beginning with its starting square.

The first two fields of each game are the initial vacancy and the
survivor. Each four-character word is a jump from one square to another.
After | the final sweep is given by its successive locations.
a1 is at the upper left and i9 at the lower right.
"""

from collections import Counter
from itertools import product
from functools import lru_cache

if not __debug__:
    raise RuntimeError("Please run without -O.")
short_game = """
e3e5 e1e3 g1e1 e6e4e2 i1g1
d1f1h1 g3e3e1 i3g3g1i1i3 g5g3 g7g5
i4g4g6 i7g7g5 h9h7 f9h9 i6g6g4g2i2i4i6
e8e6g6 c7e7g7g9 c5e5g5i5i7g7 d9f9f7h7 b1d1f1f3f5
b9d9 a7c7c9e9 h9f9d9d7d5 a9a7 c3c5c7
a3c3c1 a4c4 i9i7g7g5e5c5c3 a6a8c8c6a6a4 d3d1b1b3d3d5
a1a3a5c5e5
"""


def central():
    # Track each peg by its original position.
    pegs = {(i, j): (i, j) for i in range(9) for j in range(9) if (i, j) != (4, 4)}
    last = None
    taken = set()
    moves = short_game.split()
    for w in moves:
        assert len(w) >= 4 and len(w) % 2 == 0
        at = xy(w[:2])
        mover = pegs[at]
        assert mover != last
        for j in range(2, len(w), 2):
            q = xy(w[j : j + 2])
            assert all(0 <= x < 9 for x in q) and q not in pegs
            assert sorted(abs(x - y) for x, y in zip(at, q)) == [0, 2]
            middle = tuple((x + y) // 2 for x, y in zip(at, q))
            assert at in pegs and pegs[at] == mover and middle in pegs
            taken.add(pegs.pop(middle))
            pegs[q] = pegs.pop(at)
            at = q
        last = mover
    assert len(moves) == 31 and len(taken) == 79 and pegs == {(4, 4): (0, 0)}
    print("31 moves, 79 jumps. The peg from a1 ends alone on e5.")


def row_parity():
    # Companion to the proof in the note. If no move begins in an odd
    # zero-based row, every vertical triple with even-row ends is used once.
    must = 0
    for y in range(0, 9, 2):
        possible = []
        for mids in product((0, 1), repeat=7):
            # Each even-row square changes status once modulo two.
            changed = [int(y != 0) + int(y != 8) for _ in range(9)]
            for i, b in enumerate(mids):
                if b:
                    for j in (i, i + 1, i + 2):
                        changed[j] += 1
            if all(n % 2 for n in changed):
                possible.append(mids)
        assert len(possible) == 1
        must += sum(1 - possible[0][j] for j in (0, 2, 4, 6))
    assert must == 14
    print(
        "Row parity verified. In the restricted case 14 white squares need endpoints."
    )


games = """
a1 a1 c1a1 b3b1 d2b2 a2c2 a4a2 d3b3 f3d3 f1f3 c4a4 e4c4 e6e4 g6e6 g8g6 e8g8 g9g7 c8e8 i8g8 h1f1 h3h1 i1g1 f3h3 h4h2 f5f3 h5f5 h7h5 f7h7 d7f7 d5d7 b5d5 b7b5 d7b7 a7c7 a9a7 a6a8 a4a6 b9b7 d9b9 f9d9 i6i8 i9i7 i4i6 i2i4 f1h1 d1f1 h1h3 b7d7 i6i8 | a1 c1 c3 e3 e1 g1 g3 e3 e5 c5 a5 a7 a9 c9 e9 e7 e5 g5 g3 i3 i5 g5 g7 i7 i9 g9 g7 e7 c7 c5 c3 a3 a1
g1 a1 i1g1 f1h1 d1f1 b1d1 c3c1 a2c2 d1b1 a1c1 d3d1 d5d3 f5d5 h5f5 h3h5 a4a2 c4a4 a5a3 c6c4 a6c6 a8a6 c8a8 a9a7 c6c8 e6c6 g6e6 g8g6 i8g8 h6h8 h9h7 f9h9 f7f9 d7f7 d9d7 f9d9 i6i8 i9i7 i4i6 i2i4 g2i2 e2g2 e4e2 g4e4 g2g4 d1b1 a2a4 a6a8 i6i8 | c9 c7 c5 c3 a3 a5 c5 e5 e3 e1 g1 i1 i3 i5 g5 e5 e7 c7 a7 a9 c9 e9 e7 g7 i7 i9 g9 g7 g5 g3 e3 c3 c1 a1
c1 c1 a1c1 d1b1 c3c1 f1d1 e2c2 g2e2 g4g2 i3g3 f3h3 d3f3 d5d3 e4g4 e6e4 b5d5 b3b5 b1b3 c6e6 a6c6 a4a6 a2a4 h1f1 h3h1 i1g1 h5h3 f5h5 f7f5 d7f7 b7d7 b9b7 a7c7 a9a7 a6a8 d9b9 f9d9 f7f9 h7f7 g9g7 g6g8 i6g6 i8i6 g8i8 i9i7 f1h1 d7b7 d9d7 i6i8 i4i6 | c1 e1 e3 c3 a3 a5 c5 e5 e3 g3 g1 i1 i3 g3 g5 e5 e7 g7 g5 i5 i7 i9 g9 e9 e7 c7 a7 a9 c9 c7 c5 c3 c1
c1 c1 c3c1 e2c2 g2e2 g4g2 i3g3 h1h3 e4g4 e6e4 c6e6 a6c6 a4a6 a2a4 f1h1 i1g1 d1f1 b1d1 b3b1 b5b3 d5b5 d3d5 f3d3 h3f3 h5h3 f5h5 f7f5 d7f7 b7d7 b9b7 a7c7 a9a7 a6a8 d9b9 f9d9 f7f9 h7f7 g9g7 g6g8 i6g6 i8i6 g8i8 i9i7 f1h1 d7b7 d9d7 i6i8 i4i6 | a1 c1 e1 e3 c3 a3 a5 c5 e5 e3 g3 g1 i1 i3 g3 g5 e5 e7 g7 g5 i5 i7 i9 g9 e9 e7 c7 a7 a9 c9 c7 c5 c3 c1
i7 c1 i9i7 i6i8 i4i6 g4i4 g2g4 i2g2 g1g3 i4i2 i1g1 f1h1 d1f1 b1d1 b3b1 a1c1 d1b1 d3d1 d5d3 d3b3 f3d3 f1f3 d7d5 d9d7 b9d9 g4g2 e4g4 e6e4 e8e6 g8e8 c7c9 d9b9 a8c8 f9d9 a6a8 h9f9 h7h9 h5h7 f5h5 a4a6 f7f5 h7f7 a9c9 d9b9 c4a4 c6c4 a6c6 | a3 a1 c1 e1 e3 c3 a3 a5 c5 e5 e3 g3 g1 i1 i3 g3 g5 e5 e7 g7 g5 i5 i7 i9 g9 e9 e7 c7 a7 a9 c9 c7 c5 c3 c1
a5 a5 a3a5 a1a3 c2a2 a2a4 e2c2 g2e2 g4g2 i3g3 h1h3 e4g4 c4e4 c6c4 c8c6 a7c7 a9a7 b5b7 b3b5 d3b3 f3d3 h3f3 h5h3 f5h5 d5f5 d7d5 a6a8 b7d7 b9b7 e8c8 e6e8 g6e6 i6g6 d9b9 f1h1 i1g1 d1f1 b1d1 i8i6 g8i8 i9i7 f9d9 f7f9 g9e9 h7f7 f1h1 i6i8 i4i6 d9f9 | a5 a3 c3 c1 e1 e3 c3 c5 e5 e3 g3 g1 i1 i3 g3 g5 e5 e7 g7 g5 i5 i7 i9 g9 e9 e7 c7 a7 a9 c9 c7 c5 a5
c3 c3 c1c3 a1c1 d1b1 f1d1 e2c2 g2e2 g4g2 i3g3 f3h3 d3f3 d5d3 e4g4 e6e4 b5d5 b3b5 b1b3 c6e6 a6c6 a4a6 a2a4 h1f1 h3h1 i1g1 h5h3 f5h5 f7f5 d7f7 b7d7 b9b7 a7c7 a9a7 a6a8 d9b9 f9d9 f7f9 h7f7 g9g7 g6g8 i6g6 i8i6 g8i8 i9i7 f1h1 d7b7 d9d7 i6i8 i4i6 | c3 c1 e1 e3 c3 a3 a5 c5 e5 e3 g3 g1 i1 i3 g3 g5 e5 e7 g7 g5 i5 i7 i9 g9 e9 e7 c7 a7 a9 c9 c7 c5 c3
i3 c3 i1i3 i4i2 g4i4 e4g4 e2e4 c2e2 c4c2 c1c3 a1c1 d1b1 f1d1 h1f1 h3h1 a2c2 a4a2 f3h3 f1f3 e4c4 c4a4 e6e4 g6e6 g8g6 g5g7 i6g6 i4i6 e8g8 c8e8 c6c8 a7c7 a9a7 b5b7 d5b5 d7d5 a6a8 a4a6 f7d7 h7f7 h9h7 f9h9 i9g9 d9f9 b9d9 b7b9 c2c4 c8c6 f9h9 | i7 i5 g5 g3 g1 i1 i3 g3 e3 e1 c1 a1 a3 c3 e3 e5 c5 a5 a7 a9 c9 e9 e7 e5 g5 g7 i7 i9 g9 g7 e7 c7 c5 c3
e3 e3 e5e3 c5e5 d7d5 d9d7 f9d9 h9f9 h7h9 f7h7 f9f7 g4e4 g6g4 i6g6 i4i6 i2i4 i7i5 i4i6 i9i7 i6i8 g2i2 g4g2 g1g3 i1g1 f1h1 d1f1 d3d1 c1e1 d5d3 f5d5 f7f5 f1d1 f3f1 h3f3 h5h3 d7f7 b7d7 c9c7 a8c8 a6a8 c6a6 c8c6 a9a7 a6a8 a4a6 c4a4 c2c4 a2c2 a1c1 d1b1 a4a2 | e3 e1 g1 i1 i3 g3 e3 c3 c1 a1 a3 c3 c5 a5 a7 a9 c9 e9 e7 e5 c5 c7 e7 g7 i7 i9 g9 g7 g5 e5 e3
e3 e3 e5e3 g4e4 g6g4 e6g6 e8e6 g8e8 g6g8 i7g7 i9i7 h5h7 h3h5 f3h3 f1f3 i6i8 i4i6 d1f1 g1e1 d3d1 f3d3 i2i4 g2i2 i1i3 d1f1 b1d1 b3b1 a1c1 d3b3 d5d3 d7d5 b7d7 b9b7 a7c7 a9a7 a6a8 a4a6 c4a4 c6c4 a6c6 d9b9 f9d9 h9f9 h7h9 d1b1 i4i2 d7b7 d9d7 g8g6 | a3 a1 c1 c3 a3 a5 c5 c3 e3 e1 g1 i1 i3 g3 g5 e5 c5 c7 a7 a9 c9 c7 e7 g7 g5 i5 i7 i9 g9 e9 e7 e5 e3
a8 g5 a6a8 a4a6 a2a4 c2a2 a1a3 a3a5 e2c2 g2e2 g4g2 i3g3 f3h3 d3f3 b3d3 b5b3 e4g4 c4e4 c6c4 b7b5 c8c6 b9b7 e8c8 g8e8 d9b9 a9c9 f9d9 h9f9 h7h9 f7h7 i7g7 i9i7 f5f7 d5f5 d7d5 h5h7 h3h5 h1h3 i6i8 i4i6 f7d7 f1h1 i1g1 d1f1 b1d1 f1h1 a6a4 h7f7 d9b9 | g5 g3 g1 i1 i3 g3 e3 e1 c1 c3 a3 a5 c5 c3 e3 e5 c5 c7 a7 a9 c9 c7 e7 e5 g5 i5 i7 i9 g9 e9 e7 g7 g5
e5 e5 e3e5 e1e3 g1e1 f3f1 d3f3 i1g1 f1h1 d1f1 b1d1 c2e2 c4c2 c6c4 c8c6 a8c8 a6a8 a4a6 a2a4 a9a7 g4e4 g2g4 i2g2 i4i2 i6i4 g6i6 e6g6 e8e6 g8e8 g6g8 i7g7 f7h7 c9c7 a6a8 g4g6 i4g4 b3b1 a1c1 b5b3 b7b5 d7b7 d9d7 f9d9 h9f9 h7h9 c1e1 f1d1 i9g9 f9h9 d5d3 d7d5 | e5 e3 e1 c1 c3 a3 a5 c5 c3 e3 g3 g1 i1 i3 g3 g5 i5 i7 i9 g9 g7 g5 e5 c5 c7 a7 a9 c9 e9 e7 e5
e5 e5 e3e5 e1e3 c2e2 a2c2 a4a2 a1a3 e2e4 a6a4 a8a6 a4a2 g2e2 g4g2 i3g3 i1i3 h5h3 h7h5 i4i2 f7h7 g6g4 i6i4 i8i6 g8i8 e8g8 i9i7 i7i5 i4i6 d7f7 d9d7 b9d9 b7b9 a9c9 d7b7 d5d7 d3d5 b6b8 d9b9 f9d9 h9f9 b9b7 b3d3 b5b3 d5b5 f5d5 f3f5 h3f3 h1h3 e6g6 f1h1 | c1 a1 a3 c3 c1 e1 e3 c3 c5 a5 a7 c7 c5 e5 e3 g3 g1 i1 i3 g3 g5 i5 i7 g7 e7 c7 c9 e9 g9 g7 g5 e5
a2 a2 a4a2 a6a4 c5a5 e5c5 d3d5 a5a3 d5b5 e3e5 c7c5 b5d5 e5c5 c4c6 e7c7 b3d3 g7e7 g5g7 h7f7 e7g7 g8g6 i5g5 f5h5 g3g5 g6g4 g1g3 g4g2 e1g1 c1e1 e1e3 e3g3 d2d4 h3f3 d9d7 c7e7 b9d9 e9c9 i3i5 c9c7 c7c5 e7e5 g9e9 e9e7 g1g3 g3e3 h9h7 i2g2 i1g1 g1g3 a7c7 a1c1 c1c3 i5g5 i7i5 i9i7 i7g7 a9a7 | a2 c2 c4 e4 e2 g2 g4 e4 e6 g6 g4 i4 i6 g6 g8 e8 e6 c6 a6 a8 c8 c6 c4 a4 a2
a2 a2 a4a2 a6a4 c5a5 c7c5 c4c6 e5c5 c3a3 a4a6 e7c7 e3e5 e5e7 e1e3 f7d7 c1e1 c7e7 e3c3 c3c1 g3e3 f1d1 c1e1 g5g3 a2c2 g7g5 i4g4 f4h4 h3f3 f2f4 c9c7 c6c8 f9f7 e7g7 g5e5 a7c7 e9c9 h1f1 a9a7 a6a8 i6i4 c9a9 e1g1 g1g3 h9f9 i3i5 g7g9 i7g7 a1c1 a9a7 c1c3 i5g5 i1i3 i9i7 g9e9 e9e7 | c8 c6 c4 c2 e2 e4 g4 g2 i2 i4 g4 g6 i6 i8 g8 g6 e6 c6 a6 a8 c8 e8 e6 e4 c4 a4 a2
c2 c2 c4c2 e3c3 b3d3 c6c4 e5c5 c5c3 d3b3 e7e5 e5e3 c7e7 d1d3 a3c3 d3b3 a5a3 b1d1 e1c1 e3e1 f1d1 c1e1 d9d7 e7c7 b7d7 d6d8 g3e3 h1f1 e1g1 g7e7 g5g7 g1g3 g3g5 g8g6 g5g7 h7f7 f7d7 d8d6 i5g5 h3h5 i3i5 g5e5 a3c3 a7a5 h9h7 h6h8 b9d9 e9c9 g9e9 c9c7 e9e7 i5g5 i1i3 a1a3 a5c5 i7i5 a9a7 i9i7 | c2 a2 a4 c4 e4 e2 g2 i2 i4 i6 i8 g8 e8 e6 e4 g4 g6 e6 c6 a6 a8 c8 c6 c4 c2
c2 c2 c4c2 a3c3 c6c4 c3c5 e3c3 c2c4 c4c6 e5e3 d1d3 f2d2 a1a3 c1a1 e3c3 g5e5 g3g5 a4a2 a6a4 e5c5 c5a5 e7e5 g7e7 d7f7 a4a6 g5g7 a7a5 c7a7 g1g3 e1g1 g3e3 i3g3 c9c7 a8a6 a5a7 c7c5 a1a3 i1i3 i4i2 g1i1 g7e7 d9d7 f9d9 e7c7 i5g5 i1i3 a9c9 c9e9 e9e7 i7g7 i9i7 g9i9 i6i8 i9i7 | g8 g6 g4 g2 i2 i4 g4 e4 e2 c2 a2 a4 c4 e4 e6 g6 i6 i8 g8 e8 e6 c6 a6 a8 c8 c6 c4 c2
e2 e2 e4e2 c3e3 e2e4 g3e3 f1f3 f4f2 e4e2 e6e4 c5c3 d4f4 c7c5 e7c7 g7e7 g5g7 b7d7 e7c7 c8c6 c6c4 f9f7 f6f8 d1f1 a5c5 d5b5 i3g3 g3g5 g5e5 i5i3 h1h3 f2h2 b4d4 b3d3 a3a5 g1e1 h7f7 f8f6 b1d1 e1c1 c1c3 c3e3 b9b7 b6b8 i3g3 e9e7 c9e9 a5c5 a7a5 i7i5 i5g5 h9f9 e9g9 g9g7 a1a3 i1i3 a9a7 i9i7 | e2 c2 a2 a4 a6 a8 c8 e8 e6 e4 c4 c6 e6 g6 i6 i8 g8 g6 g4 g2 i2 i4 g4 e4 e2
e2 e2 e4e2 g3e3 g5g3 e5g5 c5e5 g6g4 d3f3 g3e3 e2e4 d7d5 f6d6 c7c5 c4c6 f8f6 e4e6 e7e5 g1g3 g4g2 e1g1 a5c5 d5b5 a3a5 c3a3 g2e2 b1b3 i3g3 a3c3 d2b2 c9c7 c6c8 e9c9 a7c7 g9e9 g7g9 i7g7 a9a7 c9a9 a6a8 i1i3 i4i2 g1i1 i9i7 i6i8 g9i9 c1e1 e1e3 i5g5 e9e7 i1i3 a1a3 a5c5 a9a7 i9i7 | c8 c6 c4 c2 a2 a4 c4 e4 g4 g2 i2 i4 g4 g6 i6 i8 g8 g6 e6 c6 a6 a8 c8 e8 e6 e4 e2
a4 a4 a6a4 c5a5 c3c5 c1c3 c6c4 c3c5 d5b5 f5d5 e3e5 g4e4 e5e3 e7e5 d5f5 g7e7 d7f7 e2e4 d4f4 d2d4 e1c1 i7g7 f7h7 g5g7 f9f7 d8f8 d9f9 b9d9 c7c9 c9e9 b1d1 g1e1 d1f1 i1g1 f1h1 g3g1 g1i1 i9i7 i6i8 g7i7 i4i6 g9i9 e9g9 g9g7 g7e7 i7i5 i5g5 g5e5 a5c5 i3g3 g3e3 a7c7 a9a7 a3c3 a1a3 i1i3 i9i7 | a4 a2 c2 c4 e4 e2 g2 i2 i4 g4 e4 e6 g6 i6 i8 g8 e8 e6 c6 a6 a8 c8 c6 c4 a4
a4 a4 a6a4 c5a5 b3b5 d4b4 f4d4 e5c5 b5d5 f2f4 a8a6 a5a7 a3a5 d3f3 f4f2 h4f4 e7e5 d1d3 d4d2 d6d4 d8d6 b1d1 b8d8 b6b8 g6g4 f4h4 f6f4 f1f3 f4f2 d1f1 h3f3 f2f4 i5g5 i7i5 g7i7 i4i6 g1e1 e9e7 c9e9 c7c5 a9c9 f9d9 h9f9 c9e9 e9g9 i2i4 g9g7 i7i5 i5i3 e1e3 a1a3 i1g1 g1g3 f8f6 i9i7 | c2 a2 a4 c4 c2 e2 e4 c4 c6 e6 e4 g4 g2 i2 i4 g4 g6 i6 i8 g8 g6 e6 e8 c8 a8 a6 a4
c4 c4 c6c4 c3c5 c8c6 c6c4 e5c5 c5c3 e3e5 e7c7 b7d7 g7e7 d7f7 g5g7 e5g5 g4g6 g2g4 e2g2 i3g3 f3h3 i5i3 g1g3 g3g5 g5i5 e1g1 c1e1 h1f1 f1d1 a1c1 d1b1 c3c1 c1a1 g7e7 i7g7 i5i7 f9f7 f7h7 a3c3 c3e3 h9f9 e9g9 g9g7 c9e9 b9b7 a4c4 e7e5 a5c5 g7g5 e9e7 a7a5 a9a7 a7c7 a1a3 i3g3 i1i3 i7g7 i9i7 | c4 e4 e2 c2 a2 a4 a6 c6 e6 e4 g4 g2 i2 i4 g4 g6 i6 i8 g8 g6 e6 e8 c8 c6 c4
c4 c4 c2c4 e3c3 e5e3 f3d3 c3e3 c5c3 g5e5 e5c5 g7g5 c6c4 e7e5 g4g6 b3d3 e3c3 b1b3 b4b2 b6b4 c3c5 c8c6 d6b6 i7g7 f7h7 i5i7 f1f3 f4f2 h3f3 f2f4 g9g7 g6g8 e9g9 e1e3 a7c7 a5a7 c1e1 c9e9 h9f9 f9d9 d8d6 a8a6 a3a5 a5a7 i7g7 i3i5 h1f1 e1g1 g1g3 a9c9 c9e9 i5g5 a1a3 e9e7 i1i3 i9i7 | g8 g6 g4 g2 i2 i4 g4 e4 e2 c2 a2 a4 c4 e4 e6 g6 i6 i8 g8 e8 e6 c6 a6 a8 c8 c6 c4
e4 e4 e6e4 g5e5 f7f5 f4f6 f9f7 f6f8 d7f7 g3g5 g7e7 g5g7 b7d7 c5c7 c8c6 e7c7 c7c5 i3g3 f3h3 i5i3 d3f3 g1g3 g3e3 b3d3 c5c3 d3f3 f2f4 e1g1 c1e1 c3c1 a5c5 d5b5 a3a5 h1f1 f1d1 c1e1 e1e3 h9f9 e9g9 c9e9 h7f7 f8f6 b9b7 g9g7 i7i5 e9e7 a2c2 a1c1 c1c3 i5g5 i3g3 a5c5 a7a5 a9a7 a7c7 i1i3 i9i7 | e4 e2 c2 c4 a4 a6 c6 c4 e4 g4 g2 i2 i4 g4 g6 i6 i8 g8 g6 e6 c6 c8 e8 e6 e4
e4 e4 g4e4 g6g4 e5g5 g4g6 e7e5 d5f5 e3e5 b5d5 e5c5 c7e7 c5c7 c3c5 f7d7 c7e7 g7g5 g3e3 d3f3 e1e3 a3c3 f3d3 c3e3 a5a3 f9f7 g5e5 e7g7 i5g5 d9f9 g1g3 i3i5 g3i3 i6i4 c1e1 e1g1 i8i6 g7i7 a7c7 a9a7 a6a8 c9a9 i3i5 i6i4 g9e9 i1i3 g1i1 i4i2 b1b3 d2b2 a3c3 i1i3 i9g9 a9a7 e9e7 g9g7 a1a3 | c8 c6 c4 c2 a2 a4 c4 e4 e2 g2 i2 i4 g4 g6 i6 i8 g8 g6 e6 c6 a6 a8 c8 e8 e6 e4
b2 b2 d2b2 c4c2 d4d2 c6c4 c8c6 e7c7 c6c8 e6c6 e4e6 b4d4 g4e4 e4c4 f6f4 f3d3 c1c3 c4c2 g2g4 a5c5 c6c4 e1e3 d3f3 e9e7 e6e8 h5f5 f8f6 g6e6 g4e4 c9c7 e8c8 b7d7 h7f7 i3g3 f3h3 a7a5 i4g4 a4a6 a1c1 c1e1 f1d1 a2a4 g9e9 d9f9 a9a7 a7a5 a4a6 i6i4 i1i3 i4i2 h1f1 i2g2 d1d3 f1f3 a6c6 i9g9 f9h9 h9h7 i8i6 i6g6 b9b7 | b2 d2 d4 f4 f2 h2 h4 f4 f6 h6 h8 f8 f6 d6 b6 b8 d8 d6 d4 b4 b2
d2 d2 d4d2 f4d4 e6e4 e3e5 c4e4 d6d4 d4f4 c6c4 g4e4 e5e3 f3d3 g2g4 f6f4 e1e3 d3f3 a5c5 c4c6 b6d6 d7d5 f7d7 i3g3 f3h3 g4e4 e9e7 d7f7 f1f3 f8f6 g6e6 b3d3 c1e1 h1f1 f1d1 a1c1 d1b1 b1b3 i1i3 a7a5 i4i2 a4a6 a2a4 h5f5 g9e9 d9f9 a9a7 a6a8 i9g9 f9h9 i6i4 i4g4 b9d9 c8c6 a4c4 d9d7 h7f7 i8i6 i6g6 i2g2 a8c8 h9h7 | d2 b2 b4 d4 f4 f2 h2 h4 f4 f6 h6 h8 f8 f6 d6 b6 b8 d8 d6 d4 d2
d2 d2 d4d2 f3d3 e1e3 e4e2 e6e4 c5e5 e4e6 f5f3 b4d4 d3d5 a5c5 c5e5 e6e4 c6e6 h4f4 h5f5 e7e5 e5g5 g6g4 g1e1 i6g6 i4i6 g6e6 e9e7 a6c6 d8d6 f7d7 c9e9 a3a5 f9d9 a9c9 d9b9 a8a6 a6a4 a1a3 a4a2 i7i5 i2i4 i4i6 i9i7 i6i8 h9f9 f9f7 d1f1 i1g1 f1h1 d7d5 b1d1 c2c4 a2c2 b7d7 f3f5 h3f3 h1h3 b9b7 g8g6 i8g8 d1d3 | f2 d2 b2 b4 d4 f4 f2 h2 h4 f4 f6 h6 h8 f8 f6 d6 b6 b8 d8 d6 d4 d2
d4 d4 d6d4 f5d5 e3e5 e6e4 g6e6 g4g6 e4g4 d8d6 f7d7 e9e7 d7f7 d6f6 c3e3 e2e4 d1d3 a3c3 d3b3 f1d1 f3f1 g1e1 d1f1 c1c3 c4c2 c6c4 i1g1 f1h1 a5c5 c5c3 a1a3 a3a5 b3d3 a6a4 a4c4 f7f5 f9f7 h6f6 i5g5 g4g6 i7i5 i4i6 i9i7 i6i8 c9e9 h9f9 f9d9 a9c9 d9b9 i2i4 i4g4 a8a6 a6c6 b1b3 g6e6 h3f3 h1h3 g8g6 i8g8 b7d7 b9b7 | d4 d2 b2 b4 d4 f4 f2 h2 h4 f4 f6 h6 h8 f8 f6 d6 b6 b8 d8 d6 d4
"""

# Each row gives maximum lengths. Listed in order are
#      any start: sweep, loop, then complement: sweep, loop.
records = {
    "a1": (33, 32, 32, 32),
    "c1": (34, 32, 33, 32),
    "a5": (32, 32, 32, 32),
    "c3": (33, 32, 32, 32),
    "e3": (32, 32, 32, 30),
    "e5": (31, 30, 31, 30),
    "a2": (26, 24, 26, 24),
    "c2": (27, 24, 27, 24),
    "e2": (26, 24, 26, 24),
    "a4": (26, 24, 26, 24),
    "c4": (26, 24, 26, 24),
    "e4": (25, 24, 25, 24),
    "b2": (20, 20, 20, 20),
    "d2": (21, 20, 21, 20),
    "d4": (20, 20, 20, 20),
}


def xy(s):
    a, b = s
    return ord(a) - 97, int(b) - 1


def orbit(s):
    x, y = xy(s)
    return tuple(sorted((abs(x - 4), abs(y - 4))))


def locate(x, y):
    return 9 * y + x


def index(s):
    return locate(*xy(s))


holes = set(range(81))
white = set(range(1, 81, 2))
segments = [
    (p, p + d, p + 2 * d)
    for d in (9, 1)
    for p in range(81)
    if (p // 9 if d == 9 else p % 9) < 7
]
black_jumps = [t for t in segments if t[0] not in white]
white_jumps = [t for t in segments if t[0] in white]


def replay():
    """Check each jump from the occupancy of the three actual squares."""
    totals = {orbit(s): [0] * 4 for s in records}
    assert len(totals) == 15
    for row in games.strip().splitlines():
        prefix, trail = row.split("|")
        vacancy, goal, *setup = prefix.split()
        cells = {xy(vacancy)}
        peg = {(i, j) for i in range(9) for j in range(9)} - cells

        def jump(a, b):
            i, j = xy(a)
            u, v = xy(b)
            assert (abs(u - i), abs(v - j)) in ((2, 0), (0, 2))
            middle = ((u + i) // 2, (v + j) // 2)
            assert (i, j) in peg and middle in peg and (u, v) not in peg, (a, b)
            assert 0 <= u < 9 and 0 <= v < 9
            peg.remove((i, j))
            peg.remove(middle)
            peg.add((u, v))

        for token in setup:
            jump(token[:2], token[2:])
        path = trail.split()
        assert setup[-1][2:] != path[0]
        for a, b in zip(path, path[1:]):
            jump(a, b)
        assert path[-1] == goal and peg == {xy(goal)}
        n = len(path) - 1
        assert len(setup) + n == 79
        values = totals[orbit(goal)]
        for k in range(4):
            if k >= 2 and vacancy != goal:
                continue
            if k % 2 and path[0] != goal:
                continue
            values[k] = max(values[k], n)
    assert all(tuple(totals[orbit(k)]) == r for k, r in records.items())
    print(len(games.strip().splitlines()), "games replayed. All lower bounds attained.")


def geometry(end):
    """All sweeps to end, grouped by length. Edge subsets from a tree."""
    x, y = end % 9, end // 9
    columns = range(x % 2, 9, 2)
    rows = range(y % 2, 9, 2)
    points = [locate(i, j) for j in rows for i in columns]
    edges = [t for t in segments if t[0] in points]
    assert len({m for a, m, b in edges}) == len(edges)
    paths = {points[0]: 0}
    # Add edges that extend a path from the root to a new vertex.
    for v in points[1:]:
        a = v - 2 if v % 9 != x % 2 else v - 18
        j = edges.index((a, (a + v) // 2, v))
        paths[v] = paths[a] ^ (1 << j)
    basis = []
    for j, (a, _, b) in enumerate(edges):
        cycle = (1 << j) ^ paths[a] ^ paths[b]
        if cycle:
            basis.append(cycle)
    assert len(basis) == len(edges) - len(points) + 1
    cycles = [0]
    for c in basis:
        cycles += [s ^ c for s in cycles]
    # For a given start the difference from the corresponding tree
    # path has even degrees. It is therefore one of these cycles.
    best = loop = 0
    patterns = []
    for first in points:
        delta = paths[first] ^ paths[end]
        for z in cycles:
            use = delta ^ z
            n = use.bit_count()
            if n < 32 and n <= best and (first != end or n <= loop):
                continue
            # Check connectivity of the selected edges.
            links = [t for j, t in enumerate(edges) if (use >> j) & 1]
            seen = {end}
            while True:
                old = len(seen)
                for a, m, b in links:
                    if a in seen or b in seen:
                        seen.update((a, b))
                if len(seen) == old:
                    break
            if any(a not in seen for a, m, b in links):
                continue
            best = max(best, n)
            if first == end:
                loop = max(loop, n)
            if n >= 32:
                board = {m for _, m, _ in links} | {first}
                patterns.append((n, first, board))
    return best, loop, patterns


def bits(s):
    return sum(1 << i for i in s)


def elimination(triples):
    """Eliminate the lowest nonzero bit, retaining the combinations."""
    rows = {}
    for i, triple in enumerate(triples):
        z = bits(triple)
        code = 1 << i
        while z:
            lead = z & -z
            if lead not in rows:
                rows[lead] = (z, code)
                break
            u, v = rows[lead]
            z ^= u
            code ^= v

    def decode(z):
        code = 0
        while z:
            k = z & -z
            if k not in rows:
                return None
            y, w = rows[k]
            z ^= y
            code ^= w
        return code

    return len(rows), decode


rank, span = elimination(segments)
rwhite, decode = elimination(white_jumps)
assert rank == 77 and rwhite == len(white_jumps) == 62


def regions():
    for i, j in product([0, 8], repeat=2):
        yield {locate(i, j)}
        yield {
            locate(abs(i - x), abs(j - y))
            for x, y in [(1, 0), (2, 0), (1, 1), (0, 1), (0, 2)]
        }


areas = list(regions())


def change(Q):
    return tuple(k for k, a in enumerate(areas) if len(a & set(Q)) % 2)


assert all(not change(t) for t in white_jumps)
assert all(len(change(t)) <= 1 for t in black_jumps)
groups = [[t for t in black_jumps if change(t) == (k,)] for k in range(8)]


@lru_cache(None)
def selections(mismatch):
    return [(g, combine(g)) for g in product(*(groups[k] for k in mismatch))]


def combine(g):
    z = 0
    for t in g:
        z ^= bits(t)
    return z


def stuck(initial, chosen, code):
    # A white jumper on an even-parity triple must either make no
    # jumps there or capture its midpoint at least twice. That midpoint
    # would need refilling by one of the selected black jumpers.
    refill = {i for a, m, b in chosen for i in (a, b)}
    forced = set(chosen)
    permitted = set(chosen)
    for i, t in enumerate(white_jumps):
        if (code >> i) & 1:
            forced.add(t)
            permitted.add(t)
        elif t[1] in refill:
            permitted.add(t)
    # A square can accumulate BOTH marks. Never erase one.
    full = set(initial)
    empty = holes - initial
    while permitted:
        possible = set()
        for a, m, b in permitted:
            if m in full and ((a in full and b in empty) or (b in full and a in empty)):
                possible.add((a, m, b))
        if not possible:
            break
        for a, m, b in possible:
            full.update([a, b])
            empty.update([a, m, b])
        permitted -= possible
    return bool(forced & permitted)


def impossible(title, end, patterns, n, loops=False, any_start=False):
    counts = Counter()

    def step(P, Q):
        mismatch = change(P ^ Q)
        budget = len(P & white) - len(Q & white)
        if len(mismatch) > budget:
            counts["over"] += 1
            return
        if len(mismatch) < budget:
            # This branch occurs only at a single-vacancy start.
            assert len(P) == 80
            counts["expand"] += 1
            for a, m, b in segments:
                if m in P and ((a in P) != (b in P)):
                    step(P ^ {a, m, b}, Q)
            return
        counts["tight"] += 1
        start = bits(P ^ Q)
        for G, z in selections(mismatch):
            c = decode(start ^ z)
            if c is None:
                continue
            counts["tested"] += 1
            assert stuck(P, G, c), (title, G, c)

    vacs = (
        [v for v in holes if span(bits((holes - {v}) ^ {end})) is not None]
        if any_start
        else [end]
    )
    for d, first, Q in patterns:
        if d == n and (not loops or first == end):
            counts["shapes"] += 1
            for v in vacs:
                counts["starts"] += 1
                step(holes - {v}, Q)
    assert counts["shapes"] > 0
    print(title, "ruled out", dict(counts))


def upper():
    for s, record in records.items():
        e = index(s)
        best, loop, patterns = geometry(e)
        print(s, "geometric", best, loop)
        # A longer final sweep would have a suffix of the indicated length.
        # Loops are even on the rectangular lattice.
        tests = [
            ("any", record[0], False, True),
            ("complement", record[2], False, False),
        ]
        for text, bound, isloop, arbitrary in tests:
            if bound == record[0] and not arbitrary:
                continue
            assert bound <= best
            if bound < best:
                impossible(
                    s + " " + text + " sweep", e, patterns, bound + 1, isloop, arbitrary
                )
        assert record[2] <= record[0]
        for i in (1, 3):
            assert record[i] % 2 == 0 and record[i] <= min(loop, record[i - 1])
            if record[i] + 2 <= min(loop, record[i - 1]):
                for n in range(record[i] + 2, min(loop, record[i - 1]) + 1, 2):
                    impossible(s + " loop", e, patterns, n, True, i == 1)
    print("All upper bounds verified.")


if __name__ == "__main__":
    central()
    row_parity()
    replay()
    upper()
