"""Disko. Check a simultaneous exact solution to all contact equations.
By Manas Agarwal with help from OpenAI Codex.
Run with Python 3.10 or later. The proof uses integer arithmetic.
"""

from itertools import combinations

if not __debug__:
    raise RuntimeError("Run without the -O option so the checks stay on.")

# One unit in this file is 10^(-10) pixel at the reference image size.
K = 10**10
tray = 48162 * K // 100
names = "ABCDEFGHIJKLMNOPQRSTU"
numbers = [5, 6, 4, 4, 5, 6, 4, 3, 6, 3, 3, 3, 2, 2, 7, 8, 4, 6, 2, 2, 3]
# Each entry gives the centre (x,y) and radius of a disc in order.
# The origin is the tray centre. The y axis points down.
base = [
    (-1627165030912, -3161994832170, 1242095761301),  # A
    (-629577338841, -750203752332, 1367869260716),  # B
    (-3248587698806, -1214545794987, 1291985772585),  # C
    (3141778444909, 1390542219601, 1024585772585),  # D
    (-2507345478667, 755687031830, 813069433528),  # E
    (1340385374578, 520034611270, 976114227415),  # F
    (1252554241933, -981995474150, 528481627081),  # G
    (-312875294778, 4238240845647, 548426310049),  # H
    (-168480194607, 1278653562313, 712725024485),  # I
    (-3539866556669, 1868264148582, 704800000000),  # J
    (-3952173540470, 586518149643, 641628555360),  # K
    (-1281368289824, 994308317004, 435914227415),  # L
    (-385150060814, -4315281637666, 452800000000),  # M
    (3155139196825, 2904869053054, 489800000000),  # N
    (-1644086022865, 2803200756078, 1408985772585),  # O
    (1213568551174, 2945020875829, 1452185772585),  # P
    (3101413946690, -954281928083, 1320585772585),  # Q
    (1152373140718, -3047835202561, 1539785772585),  # R
    (396190242068, 4344568034608, 168567000000),  # S
    (-432912982258, -2411174300746, 168567000000),  # T
    (-203955445331, 2159231292560, 168567000000),  # U
]
edges = "AB AC AM AR AT BC BF BG BI BR CE CK DF DN DP DQ EJ EK EL EO FG FI FP FQ GQ GR HO HP HS IL IO IP IU JK JO LO MR NP OP OU PS PU QR RT".split()
measure = [
    12272,
    13742,
    12729,
    10055,
    8130,
    9952,
    5196,
    5596,
    6965,
    7048,
    6300,
    4550,
    4528,
    4898,
    13899,
    14331,
    13015,
    15207,
]
required = {tuple(names.index(v) for v in tag) for tag in edges}
assert all(i < j for i, j in required)
assert len(required) == len(edges) == 44
assert len(base) == len(numbers) == 21
assert [sum(i in e for e in required) for i in range(21)] == numbers
assert all(r == tray * 35 // 1000 for x, y, r in base[-3:]) and (tray * 35) % 1000 == 0
assert len(measure) == 18


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def right_inverse(j):
    """Find integral W and d with J W^t = d I. Verify the identity directly."""
    n = len(j)
    # Start with the augmented matrix [J J^t | J]. Eliminate using
    # exact integer divisions. The identity below suffices on its own.
    mat = [[dot(u, v) for v in j] + u[:] for u in j]
    d = 1
    for k in range(n):
        row = mat[k]
        pivot = row[k]
        assert pivot > 0
        for i in range(n):
            if i != k:
                q = mat[i][k]
                mat[i] = [(pivot * x - q * y) // d for x, y in zip(mat[i], row)]
        d = pivot
    w = [row[n:] for row in mat]
    for i, u in enumerate(j):
        for h, v in enumerate(w):
            assert dot(u, v) == (d if i == h else 0)
    return w, d


def bound():
    # The x, y and radii of the first 18 discs are variables.
    # Only x and y vary on each of the three replacement discs.
    f = []
    jac = []
    for i, j in sorted(required):
        u, v, a = base[i]
        x, y, b = base[j]
        dx, dy, total = u - x, v - y, a + b
        f.append(dx * dx + dy * dy - total * total)
        g = [0] * 60
        g[2 * i], g[2 * j] = 2 * dx, -2 * dx
        g[2 * i + 1], g[2 * j + 1] = 2 * dy, -2 * dy
        for k in [i, j]:
            if k < 18:
                g[42 + k] = -2 * total
        jac.append(g)
    W, d = right_inverse(jac)
    B = 2 * max(map(abs, f)) + 1
    L = max(sum(map(abs, v)) for v in zip(*W))
    h = (B * L + d - 1) // d
    # For |z|_infinity <= B, u=W^t z/d has every coordinate <= h
    # in absolute value. Q is the quadratic part of the residual.
    # |Q(u)|_infinity <= 12 h^2. Brouwer's theorem now applies to
    # z -> -f - Q(W^t z/d) on the closed cube of radius B.
    assert max(map(abs, f)) + 12 * h * h < B
    print(
        "Equations",
        len(f),
        "variables",
        len(jac[0]),
        "cube bound",
        B,
        "coordinate error bound",
        h,
    )
    return h


def prove():
    eps = bound()
    assert eps < K // 100000
    # For the base solution, the true parameters lie within eps
    # units of the integers in the table. Retain extra clearance for
    # the continuous family in which S and T vary independently.
    margins = [0] * 21
    # Each moving disc stays inside this much extra space, since
    # centre speed < 8/3 and radius change is at most the value given.
    for k, change in [(18, 15), (19, 5)]:
        margins[k] = (11 * tray * change + 2999) // 3000
    for i, (x, y, a) in enumerate(base):
        assert a > eps
        free = tray - (a + eps) - margins[i]
        assert free > 0 and (abs(x) + eps) ** 2 + (abs(y) + eps) ** 2 < free**2
    for i, j in combinations(range(21), 2):
        if (i, j) in required:
            continue
        x, y, a = base[i]
        u, v, b = base[j]
        dx = max(0, abs(x - u) - 2 * eps)
        dy = max(0, abs(y - v) - 2 * eps)
        assert dx * dx + dy * dy > (a + b + 2 * eps + margins[i] + margins[j]) ** 2, (
            i,
            j,
        )
    assert 30 * tray > 14 * K * 1000
    for tag, p, q in [("S", "H", "P"), ("T", "A", "R")]:
        i, j, k = map(names.index, (p, q, tag))
        assert (i, j) in required and (i, k) in required and (j, k) in required
        assert base[i][2] + base[j][2] + 2 * eps < 300 * K
    assert 1 * 9 * 56 + 9 * 300 < 64 * 56
    delta = max(abs(r * K // 100 - base[i][2]) + eps for i, r in enumerate(measure))
    assert delta * 100 < 192 * K
    print("Maximum model adjustment is at most", delta, "units.")
    print("All 44 specified contacts hold for an exact packing.")
    print("All 166 other pairs are separated and all discs clear the rim.")
    print("S may vary from 3% to 5%, T from 3% to 4% of the tray radius.")


if __name__ == "__main__":
    prove()
