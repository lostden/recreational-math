"""Run the examples from the repository root, with assertions enabled."""

from argparse import ArgumentParser
from pathlib import Path
from subprocess import run
from sys import executable
from time import monotonic

ROOT = Path(__file__).resolve().parent
CORE = [
    "solids/pentacubes/symmetry-checks.py",
    "solids/pentacubes/tiling-checks.py",
    "boards/knight-tours/knight-paths.py",
    "numbers/odd-triangular/check.py",
    "numbers/prime-subset-sums/check.py",
    "numbers/keith-conjectures/audit.py",
    "numbers/digit-frequencies/check.py",
    "puzzles/disko/check.py",
    "tilings/common-figures/check.py",
    "tilings/tetrominoes/tetromino-checks.py",
    "math-magic/triples.py 2",
]
MORE = [
    "boards/prime-queen/prime-queen-checks.py",
    "boards/peg-solitaire/sweep-checks.py",
    "boards/chessboard/triangle-checks.py",
    "numbers/twin-primes/cyf-41-checks.py",
    "numbers/world-of-numbers/nine-verification.py",
    "numbers/world-of-numbers/number-checks.py",
    "numbers/world-of-numbers/palindrome-checks.py",
    "puzzles/dominoes/domino-checks.py",
    "puzzles/interplay/interplay-checks.py",
    "puzzles/tantrix/three-loops.py",
    "puzzles/vee-21/vee-21-checks.py",
    "puzzles/vee-21/locked-vees-checks.py",
    "tilings/cross-and-bar/cross-checks.py",
    "tilings/hexomino-guide/hexomino-guide-checks.py",
    "tilings/isolated-pentominoes/pentomino-rectangles-checks.py",
    "tilings/isolated-hexominoes/hexomino-checks.py",
    "tilings/superforms/pentomino-checks.py",
    "math-magic/theorem.py",
    "math-magic/boxes.py",
    "math-magic/slices.py",
    "math-magic/verify_grids.py",
    "math-magic/extra.py",
    "math-magic/sevens.py",
    "math-magic/pairs.py",
]
if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O. The checks use assertions.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--extended", action="store_true", help="Run additional Python checks"
    )
    parser.add_argument(
        "--node", action="store_true", help="Add Math Magic JavaScript checks"
    )
    args = parser.parse_args()
    jobs = CORE + (MORE if args.extended else [])
    if args.node:
        jobs += [
            "math-magic/verify.cjs --witnesses",
            "math-magic/two.cjs",
            "math-magic/three.cjs",
        ]
    failed = []
    for job in jobs:
        script, *options = job.split()
        path = ROOT / script
        cmd = [executable, "-B", "-X", "utf8"] if path.suffix == ".py" else ["node"]
        print(f"\n>>> {job}", flush=True)
        start = monotonic()
        result = run(cmd + [path.name] + options, cwd=path.parent)
        if result.returncode:
            failed.append(job)
        print(
            f"{'FAIL' if result.returncode else 'PASS'}  {job}  ({monotonic() - start:.2f}s)",
            flush=True,
        )
    print(f"\nPassed {len(jobs)-len(failed)} of {len(jobs)} commands.")
    if failed:
        raise SystemExit("Failed commands\n" + "\n".join(failed))
