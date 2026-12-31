# How many different primes come from ten primes?

**Manas Agarwal, with OpenAI Codex**

[Shyam Sunder Gupta’s Can You Find 39](https://shyamsundergupta.net/canyoufind.htm#cyf39) credits the bounds and the example with 279 distinct prime sums, or 269 without singletons. The example below is a later improvement.

Gupta’s [31 December 2026 update](https://shyamsundergupta.net/whatisnew.htm) also mentions contributions to this problem by Rahid Zaman, Alan Zimmermann and me.

I get **422** if singletons count, and **412** if each sum has to use two or more entries. Each of the ten entries can be used at most once in a given sum.

The [two-page proof](cyf-39.pdf) answers [Can You Find 39](https://shyamsundergupta.net/canyoufind.htm) on Shyam Sunder Gupta’s site. The key step is to handle the prime 5 separately. A change of two signs gives a simultaneous nonzero assignment modulo 5 for all 422 linear forms. For existence, I use the unconditional linear equations in primes theorem as stated in [Tao and Teräväinen, Theorem 1.6](https://arxiv.org/pdf/2107.02158#page=5).

## A numerical example

I found a slightly better example after writing the note. The ten primes

    67, 463, 487, 683, 1033, 1607, 3413, 4127, 4973, 6247

give **284** different prime sums, or **274** without singletons. The proof of the maximum is an existence argument. I do not have a ten-prime example that attains it.

Run `python check.py` in this folder with assertions enabled. It checks the residue counts, the sign switch and both numerical examples. It takes the cited theorem as given.
