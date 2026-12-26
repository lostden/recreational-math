"""Check endpoints and consistency. The C# programs enumerate the interiors."""

from collections import Counter
from pathlib import Path
import csv

if not __debug__:
    raise SystemExit("Run without -O.")


def check(path, partial):
    seen = set()
    with path.open(encoding="ascii") as f:
        for row in csv.DictReader(f):
            v = {k: int(x) for k, x in row.items()}
            e, d, f0 = v["exponent"], v["distinct"], v["repeats"]
            assert (e, d, f0) not in seen
            seen.add((e, d, f0))
            n, a, b, s, x = (
                v[k]
                for k in ("count", "first_root", "last_root", "sum_roots", "xor_roots")
            )
            if n == 0:
                assert a == b == s == x == 0
                continue
            assert 0 < n <= b - a + 1
            assert a * n <= s <= b * n and x % 2 == s % 2
            if n == 1:
                assert a == b == s == x
            if partial:
                stop = v["stop_exclusive"]
                assert v["start"] <= a <= b < stop
                assert (stop - 1) ** e < 10 ** (d * f0) <= stop**e
            for r in (a, b):
                assert sorted(Counter(str(r**e)).values()) == [f0] * d
    print(path.name, len(seen), "rows checked")


folder = Path(__file__).resolve().parent
check(folder / "counts.csv", False)
check(folder / "upper-ranges.csv", True)
