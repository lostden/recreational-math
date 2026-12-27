# How small can an isolated pentomino rectangle be?

Pick two different pentominoes and use at least one of each. Copies of the second shape must stay apart, even at their corners. How few pieces can fill a rectangle?

George Sicherman’s [Isolated Pentomino Pair Rectangles](https://sicherman.net/n5rectpairsep/index.html) credits Manas Agarwal for these two solutions and the proofs for the 56 pairs marked ×, with help from OpenAI Codex.

| V with isolated I | T with isolated L |
| :---: | :---: |
| [![32 by 35 rectangle with 30 isolated gold I pieces among 194 V pieces](vi.png)](vi.png) | [![30 by 40 rectangle with 44 isolated gold L pieces among 196 T pieces](tl.png)](tl.png) |
| **224 pieces** on a 32 × 35 board | **240 pieces** on a 30 × 40 board |
| 194 V’s and 30 gold I’s | 196 T’s and 44 gold L’s |

The gold pieces can touch the edge of the board. In the first drawing, 10 of the 30 gold bars do. In the second, 26 of the 44 gold L’s reach the edge.

## Checking the results

The [full note](isolated-pentomino-rectangles.pdf) covers 132 ordered pairs. It gives 75 minimum rectangles and rules out 56 pairs. The remaining case is V with isolated W.

* Run `python pentomino-rectangles-checks.py` to check the tilings and the computer-assisted impossibility arguments. The note gives a separate hand proof for I with isolated X.
* To draw the boards, run `python draw-rectangles.py` with Pillow installed. The [placement file](isolated-pentomino-placements.csv) lists the five squares of each piece as (column, row), starting at (0, 0) in the upper left.

The pictures show that the two sizes work. To rule out smaller rectangles, run the following in this directory with PowerShell 7.4 or later and .NET 8 or later.

```powershell
Add-Type -TypeDefinition (Get-Content -Raw ./minimum-rectangles.cs) -CompilerOptions '/optimize'
[RectangleCheck]::Prove("VI")
[RectangleCheck]::Prove("TL")
```

The search gives lower bounds of 224 for V/I and 240 for T/L. Each bound matches the number of pieces in the corresponding drawing.
