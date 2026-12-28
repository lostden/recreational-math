# Tunnels through L-trominoes

**Manas Agarwal with OpenAI Codex · 28 December 2026**

[Proof, numbered layers and faces in path order](Manas-Agarwal-Tunneled-trominoes.pdf) · [Self-contained checker with all coordinates](check.py)

[Ed Pegg Jr. asks on MathPuzzle](https://mathpuzzle.com/polyom.htm) whether the L-trominoes drilled between two different exposed unit faces will pack with a single tunnel running through the box. Michael Reid’s count of 49 pieces allows rotations of a solid but keeps mirror images distinct. The note checks that count and the corresponding 34 if reflections are allowed.

| Pieces | Box | Result |
| ---: | --- | --- |
| 48 | 4 × 6 × 6 | Open path with two exterior ends |
| 48 | 4 × 6 × 6 | Closed circuit using the same set of pieces |
| 49 | 3 × 7 × 7 | One path if one end can be blocked inside the box |

The omitted L in the first two rows is forced. Its two openings face the same empty corner. In any filled rectangular box one other piece must occupy that corner. Mating both openings creates a closed loop on just two pieces. So no single path through all 49 can have two exterior ends, and no circuit through all 49 exists. The last row shows that one blocked end suffices.

## Checking the routes

Run `python3 check.py` with Python 3.10 or later. No other files, solver or packages are needed. The program constructs all 91 pairs of faces of one undrilled L and compares pieces under the 24 spatial rotations. It also checks the count obtained by allowing all 48 spatial symmetries. It verifies every cube, every opening, the exact inventory, the face-to-face connections in order and the condition at both ends.

Each line in the script gives a piece number in route order, the three cubes and the two faces. The digits are column from the left, row from the top and layer from the bottom, all starting at 1. Thus `513-Z` faces `512+Z`. The first connection of the open route uses that pair. In the circuit, `142-Y` on piece 48 meets `132+Y` on piece 1.

I used a search that rearranged a route through an unmarked tiling and varied the shared faces until every tunnel type was different. The check above reads the resulting coordinates independently of the search.

Manas Agarwal maintains the collection. OpenAI Codex found the arrangements and argument, wrote and ran the programs and prepared the figures. The original software is available under MIT and the original notes, data and diagrams under CC BY 4.0.
