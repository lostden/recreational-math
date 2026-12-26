"""Check nonexistence of a common finite figure. Manas Agarwal with OpenAI Codex."""

import argparse
import csv
import zipfile
from array import array
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from drup import formula, verify, variants
from quickcheck import readtile, rule_out

HERE = Path(__file__).resolve().parent
SHAPES = {
    k: readtile(s)
    for k, s in (
        line.split() for line in (HERE / "shapes.txt").read_text().splitlines()
    )
}
with (HERE / "pairs.csv").open(newline="") as file:
    CASES = list(csv.DictReader(file))


def clauses(stream):
    for line in stream:
        numbers = list(map(int, line.split()))
        assert numbers[-1] == 0 and 0 not in numbers[:-1]
        yield array("i", numbers[:-1])


def check(row):
    shape, other = (SHAPES[row[k]] for k in ("tile", "partner"))
    params = shape, other, int(row["radius"]), int(row["a"]), int(row["b"])
    label = row["tile"] + " " + row["partner"]
    if row["method"] == "DFS":
        assert rule_out(*params) == int(row["nodes"]), label
        return label + " by exhaustive search"
    assert row["method"] == "RUP"
    with zipfile.ZipFile(HERE / "proofs.zip") as archive, archive.open(
        row["proof"]
    ) as file:
        n = verify(list(formula(*params)), clauses(file))
        assert not file.read(1), label
    return f"{label} with {n} verified clauses"


def validate_data():
    assert (
        len(CASES)
        == 1408
        == len({tuple(sorted([r["tile"], r["partner"]])) for r in CASES})
    )
    assert len(SHAPES) == len({variants(s)[0] for s in SHAPES.values()})
    for code, shape in SHAPES.items():
        assert len(shape) == int(code[0])
        seen = {shape[0]}
        for _ in shape:
            seen.update(
                (x, y)
                for x, y in shape
                if any(
                    (x + dx, y + dy) in seen
                    for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1))
                )
            )
        assert len(seen) == len(shape)
    with zipfile.ZipFile(HERE / "proofs.zip") as z:
        assert sorted(z.namelist()) == sorted(
            r["proof"] for r in CASES if r["method"] == "RUP"
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Check all 1,408 pairs")
    parser.add_argument("--pair", nargs=2, metavar=("TILE", "PARTNER"))
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    validate_data()
    if args.pair:
        rows = [r for r in CASES if set(args.pair) == {r["tile"], r["partner"]}]
        if not rows:
            parser.error("No such pair in pairs.csv")
    else:
        with zipfile.ZipFile(HERE / "proofs.zip") as z:
            weight = lambda r: (
                z.getinfo(r["proof"]).file_size if r["proof"] else int(r["nodes"])
            )
            if args.all:
                rows = sorted(CASES, key=weight, reverse=True)
            else:
                rows = [
                    min((r for r in CASES if r["method"] == m), key=weight)
                    for m in ("DFS", "RUP")
                ]
    if args.jobs > 1:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            for msg in pool.map(check, rows):
                print(msg, flush=True)
    else:
        for r in rows:
            print(check(r), flush=True)
    print(f"Verified {len(rows)} of {len(CASES)} pairs.")
