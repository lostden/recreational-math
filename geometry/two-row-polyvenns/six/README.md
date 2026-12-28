# Six sets in two rows

[Illustrated note](Manas-Agarwal-Six-set-PolyVenn.pdf) · [Matrix](trees.txt) · [Short check](check6.py)

Manas Agarwal with OpenAI Codex

This gives a counterexample to Conjecture 5 on p. 162 of Bette Bultena, Matthew Klimesh and Frank Ruskey, [*Minimum Area Polyomino Venn Diagrams*](https://doi.org/10.20382/jocg.v3i1a8), JoCG 3 (2012), 154–167. It is Conjecture 4.1 in the [preprint](https://webhome.cs.uvic.ca/~ruskey/Publications/VennPoly/MinAreaVenn.pdf). The claim concerns the diagram itself, with no claim of priority.

In their notation this is a (1,5)-polyVenn. Every integer from 0 through 63 occurs once, with binary digits specifying membership. Each color is a 32-square tree with a single simple perimeter of length 66. Zero is in the top right corner, open to the exterior.

Run `python check6.py` using Python 3 without optimization. It reads the two rows embedded in the file, checks them against `trees.txt` when present, follows each exposed boundary edge, runs a separate flood fill and checks each join. The existence result needs no search or external package.

## A reproducible lower bound

```sh
c++ -std=c++20 -O3 moves.cpp -o moves
./moves 500000 trees.txt visited.txt
python recount.py visited.txt
```

Starting at the printed example, exchange two words in different columns or reverse a column interval. Keep zero at the right end and require all six sets to connect after orienting each column. The score in `moves.cpp` is twice the component count described in the note. Every word already occurs exactly once, so 12 is optimal. We discard boards where two bits have identical column multiplicities. For the rest, those multiplicities put the six bits in a unique order. The search ends when no further such boards are reachable, well below the 500,000 safety limit.

| Choices when orienting from the right | Sequences of unordered pairs | Diagrams |
| --- | ---: | ---: |
| All joins forced | 14,336 | 14,336 |
| One free join | 4,480 | 8,960 |
| Total | **18,816** | **23,296** |

The independent recount fixes zero in the upper right, tries the allowed row choices and compares the six sorted 64-bit incidence masks of every diagram. Since zero is unique, no further axis reflection or half-turn can identify two of them. It checks all 23,296 explicitly. There are 8,448 with six trees, 13,760 with five and 1,088 with four. These counts describe this family only. The number of diagrams outside it is unknown to me.

## Discovery

The [original seed](sixset.txt) was found by a randomized search. The [CUDA kernel](route.cu) shows the move costs and acceptance rule. Each lane holds one permutation of all 64 integers. Short batches of exchanges, occasional reversals, random restarts and resampling of near solutions led to the seed. Starting the deterministic search from either this seed or `trees.txt` gives exactly the same 18,816 unordered boards. The kernel is included for reference. It is unnecessary for either check.

The code is MIT licensed. The note and diagrams are CC BY 4.0. I used OpenAI Codex to develop and run the searches, check the results and prepare the note.
