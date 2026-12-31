# Twin primes from a quadratic

[Shyam Sunder Gupta’s Can You Find 41](https://shyamsundergupta.net/canyoufind.htm#cyf41) lists six examples credited to Manas Agarwal with OpenAI Codex. I used Codex for the search, verification and write-up.

Gupta mentions the improved counts in his [31 December 2026 update](https://shyamsundergupta.net/whatisnew.htm).

For each integer input from 1 through N, take the absolute value of the quadratic. Count the centre once if its two neighbours are prime. The last column uses a polynomial that stays positive throughout the interval.

| N | Distinct pairs | Distinct pairs with a positive polynomial |
| ---: | ---: | ---: |
| 1,000 | 282 | 265 |
| 10,000 | 1,896 | 1,698 |
| 100,000 | 12,837 | 11,804 |

These are lower bounds. The [updated note](cyf-41-update.pdf) gives the polynomials. Run `python cyf-41-checks.py` to verify the counts by trial division.
