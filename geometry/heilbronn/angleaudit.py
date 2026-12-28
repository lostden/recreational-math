"""Check the rational arithmetic for both Heilbronn tables.
Manas Agarwal with OpenAI Codex. MIT license.
Python 3.10 or later. Requires parameters.csv in the same directory.
The geometric reduction and use of the integral are proved in Lean.
"""
import csv
from fractions import Fraction as F
from pathlib import Path

# Coefficients in increasing powers of u.
P = (23316480, 440704832, 2090288704, 3406809696, 2006899528, 382234745, 15728640)
Q = (46126080, 761080320, 2854051200, 3329726400, 1248647400, 124864740, 1486485)


def polynomial(coef, u):
    v = 0
    for c in reversed(coef):
        v = v*u + c
    return v


def derivative(coef, u):
    return polynomial([i*c for i, c in enumerate(coef) if i], u)


def identity():
    # Degree at most 13. Fourteen distinct values determine the polynomial.
    for u in range(14):
        p, q = polynomial(P, u), polynomial(Q, u)
        cross = derivative(P, u)*q - p*derivative(Q, u)
        if (2-u)*p*q - 2*(1-u)*u*cross != q*q + 23380387430400*(1-u)**13:
            raise ValueError("derivative identity")
    if not all(c > 0 for c in Q):
        raise ValueError("denominator coefficients")


def test(shape, n, k, b, theta, kappa):
    faces = 2*n-k-2
    if faces*b >= 1:
        return "triangulation"
    if theta < 0 or kappa <= 0:
        raise ValueError("bad parameter")
    u = 4/(4+theta)
    angle = u*polynomial(P, u)/polynomial(Q, u)
    d = faces-F(683, 8192)*k
    if d < 0:
        raise ValueError("sign of area coefficient")
    if shape == 'triangle':
        w = (1+kappa**2-d*b)/(2*kappa)
        lhs = 3*angle*(3+theta*w)**2
    elif shape == 'square':
        w = (2+4*kappa**2/3-2*d*b)/(2*kappa)
        lhs = 2*angle*(4+theta*w)**2
    else:
        raise ValueError("unknown shape")
    if w < 0 or lhs > b*k**3:
        raise ValueError((shape, n, k, "weighted inequality failed"))
    return "weighted" if theta else "classical"


def main():
    identity()
    expected = {(s, n) for s, start in [('square', 10), ('triangle', 9)]
                for n in range(start, 37)}
    actual = {}
    cases = set()
    weighted = 0
    with Path(__file__).with_name('parameters.csv').open(encoding='ascii') as f:
        for row in csv.DictReader(f):
            shape, n, k = row['domain'], int(row['n']), int(row['hull'])
            b, old = F(row['bound']), F(row['prior'])
            if not 0 < b < old or not 3 <= k <= n or (shape, n, k) in cases:
                raise ValueError("range, prior bound or repeated row")
            if actual.setdefault((shape, n), (b, old)) != (b, old):
                raise ValueError("inconsistent bound")
            result = test(shape, n, k, b, F(row['theta']), F(row['kappa']))
            if result != row['test']:
                raise ValueError("wrong certificate type")
            weighted += result == "weighted"
            cases.add((shape, n, k))
    if set(actual) != expected or cases != {(s, n, k) for s, n in expected for k in range(3, n+1)}:
        raise ValueError("coverage")
    print("Polynomial identity checked.")
    print(len(actual), "strict improvements,", len(cases), "hull sizes,", weighted, "weighted cases.")


if __name__ == '__main__':
    main()
