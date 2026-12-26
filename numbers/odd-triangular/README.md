# Odd digits in triangular numbers

[Can You Find 55](https://shyamsundergupta.net/canyoufind.htm) inspired this search for $n$ such that both $n$ and $T_n=n(n+1)/2$ use all five odd digits and no even digit.

[check.py](check.py) gives six examples with 36, 39, 41, 42, 44 and 46 digits in $n$. Run `python check.py` to print them. The program checks the digit sets, recomputes the triangular number by decimal long multiplication and checks $8T_n+1=(2n+1)^2$. These are existence examples. Completeness and maximality are open here.
