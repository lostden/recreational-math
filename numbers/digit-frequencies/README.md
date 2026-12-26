# Equal digit frequencies in powers

How many positive integers $r$ have the property that $r^e$ has exactly $d$ distinct decimal digits, each occurring $f$ times? Use the usual representation without leading zeros. The notation `P2(4.5)` in the programs means $e=2$, $d=4$ and $f=5$. The answer for that example is 210.

* [counts.csv](counts.csv) contains 36 complete computations. The last four columns record the first and last roots, the sum of all roots and their bitwise XOR. Zero endpoints indicate an empty set. Read these as integers, since spreadsheets can silently round large values.
* [upper-ranges.csv](upper-ranges.csv) records **two partial searches** over the stated half-open root intervals. Each interval reaches the last possible root for that digit length, so the largest hit is a global maximum. The counts and smallest hits describe only the listed intervals.
* `python check.py` checks consistency and raises the endpoint roots to the specified power, then counts their digits. It cannot establish completeness. The C# programs below perform the enumeration.

## Reproduce a count

From this directory, with PowerShell 7.4+ and .NET 8+ installed, try

```powershell
Add-Type -TypeDefinition (Get-Content -Raw ./SparseSquares.cs) -CompilerOptions '/optimize'
[SparseSquares]::Count(4,5,7,7)
```

The last two arguments determine how many digits to fix at either end. Each prefix bounds the root by an interval. Each suffix restricts its residue. The search tests the remaining candidates against the required digit multiplicities. See the comments at the top of each listing for the splits used on larger cases.

| Program | Coverage |
| --- | --- |
| [SquareCount.cs](SquareCount.cs) | Three repeats for 6, 7 or 8 digits and five repeats for 5 digits |
| [SparseSquares.cs](SparseSquares.cs) | Remaining square cases, including the example above |
| [SparseCubes.cs](SparseCubes.cs) | Cubes with $(d,f)=(5,7)$ or $(6,6)$ |
| [MorePowers.cs](MorePowers.cs) | Cubes, fourth and fifth powers by forward differences |
| [MoreDirect.cs](MoreDirect.cs) | Alternate check by multiplication in base $10^8$ |
| [Audit.cs](Audit.cs), [Again.cs](Again.cs), [AgainCube.cs](AgainCube.cs) | Additional enumerators for the square and cube counts |

For the higher powers, load `MorePowers.cs` in the same way and call `[PowerCounts]::Find(e,length,f,g)`. Here `length` is $df$. The last two arguments let one pass check two frequencies. Repeat the first frequency when only one is wanted. For instance `[PowerCounts]::Find(3,35,5,7)` gives 8,584 and 3. Use `Range` with the two additional endpoints from the partial table to reproduce an interval. The direct implementation uses class `DirectCounts` and writes a CSV to the current directory. Run output-producing checks in a fresh folder.

Each complete pass considers the positive roots from the ceiling of the $e$th root of $10^{df-1}$ up to, but excluding, the ceiling of the $e$th root of $10^{df}$. Some passes take hours. A step of three is used only when the digit sums force a multiple of three. The difference method initializes consecutive powers exactly and advances the differences by addition. The programs test the actual decimal multiplicities of hits. I include a single complete enumeration for $(3,7,5)$ and make no claim of a second full pass for that row.
