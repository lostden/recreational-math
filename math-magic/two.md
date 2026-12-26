# Completing every two-row case

For width w ≥ 11 let M(d) = floor(99/d) − floor(9/d), the number of two-digit multiples of d. Because w distinct columns are required, any feasible divisor satisfies M(d) ≥ w. Also d ≤ 99/w ≤ 9. Here are the resulting sharp maxima. The shorter widths are covered by the finite verifier.

| Width w | Maximum divisor |
|---|---:|
| 11 | 8 |
| 12–13 | 7 |
| 14–15 | 6 |
| 16–18 | 5 |
| 19–22 | 4 |
| 23–30 | 3 |
| 31–45 | 2 |
| 46–90 | 1 |

For d from 1 to 9, the counts M(d) are 90, 45, 30, 22, 18, 15, 13, 11, and 10 respectively. A width over 90 is impossible.

In the constructions below each two-digit number is one column. Except for the two explicit lists for d = 7, use the stated start and end columns and insert enough unused two-digit multiples of d in increasing order between them to reach the desired width. All first columns have two different nonzero digits, so both rows have w digits and differ. Since w > 2, neither row can equal a column.

- **d = 8.** Start with 32 and finish with 16, 24, 80. The row endings are 128 and 640.
- **d = 7.** For w = 12 use 91, 35, 56, 21, 14, 84, 42, 28, 63, 70, 77, 98. For w = 13 use 56, 63, 21, 70, 91, 42, 35, 84, 77, 98, 14, 28, 49. Read the two rows to check divisibility.
- **d = 6.** Start with 12 and finish with 42. Use all 15 multiples, omitting 30 when w = 14. Both rows end in even digits. Each row’s digit sum is divisible by three, and this is preserved when omitting 30.
- **d = 5.** Start with 15 and finish with 50.
- **d = 4.** Start with 32 and finish with 16, 20. The row endings are 12 and 60.
- **d = 3.** Start with 12. Use all 30 multiples except the first 30−w terms of the list 30, 33, 36, 60, 63, 66, 90. Each of the two digit sums is divisible by three before and after these omissions.
- **d = 2.** Start with 12 and finish with 20.
- **d = 1.** Start with 12.

Run `node two.cjs` to verify all 80 constructions and upper bounds. Add `--show` to print each pair of rows.
