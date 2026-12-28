"""Verify the existing 38-block upper bound from the La Jolla repository."""
from itertools import combinations
from pathlib import Path
B=[tuple(sorted(map(int,l.split()))) for l in Path(__file__).with_name("example38.txt").read_text().splitlines()]
if len(B)!=38 or len(set(B))!=38 or any(len(set(b))!=6 or len(b)!=6 for b in B):
    raise ValueError("Expected 38 different sets of size six")
T={t for b in B for t in combinations(b,3)}
if T!=set(combinations(range(1,17),3)):
    raise ValueError("Check triple coverage")
print("38 distinct blocks, all 560 triples covered.")
