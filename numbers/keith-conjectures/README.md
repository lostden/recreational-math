# Two searches for Mike Keith’s integer conjectures

**Manas Agarwal, with OpenAI Codex**

I extended two of the checks on [Mike Keith’s conjectures page](https://www.cadaeic.net/conjectures.htm). The [three-page note](integer-conjectures.pdf) explains what was searched and why the finite searches cover their stated ranges. **Both conjectures remain open beyond those ranges.**

## Repdigit polygonal numbers

Among all 900 positive decimal repdigits of one to 100 digits, just six representations have weight at least 1. I counted a one-digit number as a repdigit. Omit the last row if the digit has to repeat.

| Repdigit | Polygonal order | Index | Weight |
| ---: | ---: | ---: | ---: |
| 666 | 3 | 36 | 12 |
| 6666 | 9 | 44 | 44/9 |
| 66 | 3 | 11 | 11/3 |
| 55 | 3 | 10 | 10/3 |
| 66 | 6 | 6 | 1 |
| 6 | 3 | 3 | 1 |

[The counts](weight-counts.csv) give one line per repdigit, with the number of indices tested, the number of representations of index at least 2, and the highest weight among them. Zeroes in the last three columns mean there was no such representation. For index 1 the value is always 1 and the weight is at most 1/3.

Use Python 3.10 or later with [python-flint](https://pypi.org/project/python-flint/). From a working directory where you want to write `weight-counts.csv`, run

```sh
python -m pip install python-flint==0.9.0
python weights.py
```

[The checker](weights.py) needs no network access once installed. I used the arithmetic in [Patrick De Geest’s World of Numbers table](https://www.worldofnumbers.com/repunits.htm) to supply the numerical hints. The checker proves primality with [FLINT](https://flintlib.org/doc/fmpz/fmpz_is_prime.html), verifies every product and compares the number of indices with the divisor count. I got the same file by enumerating every divisor directly.

## Four-base palindromes

For **10 ≤ n < 10⁵⁰**, just 121, 373 and 786435 are palindromes in at least four bases from 2 through 10. Only 121 is a square. I excluded single-digit decimal inputs. The number 10 works in three bases only.

To check the logs, run `python audit.py` here with assertions enabled. It generates all palindromes up to 10⁸ separately in each base, checks coverage of the 126 sets, computes the subdivision sizes by inclusion and exclusion, and independently checks the six coprime sets below 10²⁰.

For the full run, use a recent Clang compiler that supports `_BitInt(384)`. Both C++ programs use integer arithmetic. Elapsed times in the logs will vary.

```sh
clang++ -std=c++20 -O3 branch.cpp -o branch
clang++ -std=c++20 -O3 sweep.cpp -o sweep
./branch 50 > branch50.txt
./sweep 50 > sweep50.txt
./sweep 20 > quick20.txt
python audit.py
```

* [branch.cpp](branch.cpp) covers the 120 sets with a common factor between two or more of their bases. [Results](branch50.txt)
* [sweep.cpp](sweep.cpp) handles the six pairwise coprime sets. [Results](sweep50.txt) and [short run](quick20.txt)
* [audit.py](audit.py) checks the reported counts and the smaller ranges. Repeating the full search requires the C++ programs.

The largest range uses 192-bit unsigned integers, with a double-width intermediate in the division shortcut. A base power just above the search limit is at most 10⁵¹. Before a new modulus is introduced, the previous one is smaller than the width being split, and it grows by at most a factor of 10. This leaves room for the additions and digit reversals.

The question, including the original examples and earlier limits, is Mike Keith’s. I used OpenAI Codex to develop and run the searches, prepare the note and check the results.
