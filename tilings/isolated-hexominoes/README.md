# Isolated hexomino pairs

[Andrew Bayly’s table](https://andrewbayly.github.io/2025/05/08/isolated-hexomino-pair-rectangles.html) credits George Sicherman and me, Manas Agarwal, with OpenAI Codex acknowledged for helping me. In Bayly’s version, copies of the piece in the column must stay apart. This means that exchanging the row and column can give a different answer.

My [illustrated note](hexomino-pairs.pdf) and [case list](hexomino-pairs.csv) cover 293 ordered pairs. The list distinguishes proven minima from upper bounds. Its comparison column records the sizes when I submitted the results.

Run `python hexomino-checks.py` to check the placements and exclusions. Use `--minima` for the separate minimum-size searches. I used OpenAI Codex for the searches, proofs and checks.
