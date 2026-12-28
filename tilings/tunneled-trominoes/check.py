"""Check L-tromino tunnels from the coordinates alone. Python 3.10 or later.
Manas Agarwal with OpenAI Codex, 28 December 2026. MIT license.
The numbered lists are included below. Run without arguments.
"""
from itertools import product, permutations, combinations
from collections import Counter


def require(ok, message):
    if not ok:
        raise ValueError(message)


def poses(reflect):
    for order in permutations(range(3)):
        inv = sum(order[i] > order[j] for i, j in combinations(range(3), 2))
        for signs in product((-1, 1), repeat=3):
            if reflect or ((inv + signs.count(-1)) % 2 == 0):
                yield order, signs


def shape(cells, faces, reflect=False):
    # Faces are ordered pairs (cube, neighboring position). Forget route direction.
    variants = []
    for order, signs in poses(reflect):
        def turn(pt):
            return tuple(pt[i]*s for i, s in zip(order, signs))
        block = list(map(turn, cells))
        least = tuple(map(min, zip(*block)))

        def shift(v):
            return tuple(a-b for a, b in zip(v, least))

        solid = tuple(sorted(map(shift, block)))
        holes = tuple(sorted((shift(turn(p)), shift(turn(q))) for p, q in faces))
        variants.append((solid, holes))
    return min(variants)


def catalog(reflect=False):
    tri = {(0, 0, 0), (1, 0, 0), (0, 1, 0)}
    faces = []
    for p in tri:
        for i in range(3):
            for step in (-1, 1):
                q = list(p)
                q[i] += step
                q = tuple(q)
                if q not in tri:
                    faces.append((p, q))
    require(len(faces) == 14, "exposed faces")
    all_types = set()
    corner = set()
    for a, b in combinations(faces, 2):
        key = shape(tri, (a, b), reflect)
        all_types.add(key)
        if a[1] == b[1]:
            corner.add(key)
    require(len(all_types) == (34 if reflect else 49), "type count")
    require(len(corner) == 1, "one inward pair")
    return all_types, corner


def cell(s):
    require(len(s) == 3 and s.isdigit(), "expected xyz")
    return tuple(map(int, s))


def opening(s):
    require(len(s) == 5 and s[3] in "+-" and s[4] in "XYZ", "expected xyz+X or similar")
    p = cell(s[:3])
    q = list(p)
    q['XYZ'.index(s[4])] += (1 if s[3] == '+' else -1)
    return p, tuple(q)


def check(text, dims, style):
    box = set(product(*(range(1, k+1) for k in dims)))
    used = set()
    types, corner = catalog()
    expected = types if style == 'hidden' else types - corner
    records = []
    labels = []
    for i, line in enumerate(text.strip().splitlines(), 1):
        tag, h, a, b, enter, leave = line.split()
        require(int(tag) == i, "bad path numbering")
        cells = {cell(h), cell(a), cell(b)}
        require(len(cells) == 3 and cells <= box-used, "overlap or coordinate out of range")
        used.update(cells)
        cells_in, cells_out = opening(enter), opening(leave)
        require(cells_in != cells_out, "same opening twice")
        for p, q in (cells_in, cells_out):
            require(p in cells and q not in cells, "face not on this piece")
        labels.append(shape(cells, (cells_in, cells_out)))
        records.append((cells_in, cells_out))
    require(used == box, "box not filled")
    # The catalog compares the whole solid, so this also checks the L shape.
    require(Counter(labels) == Counter(expected), "missing, repeated or incorrect piece")
    for first, second in zip(records, records[1:]):
        require(first[1] == second[0][::-1], "break in the tunnel")
    initial = records[0][0]
    final = records[-1][1]
    if style == 'circuit':
        require(final == initial[::-1], "circuit not closed")
    elif style == 'open':
        require(initial[1] not in box and final[1] not in box, "one end is not outside")
    elif style == 'hidden':
        require(labels[0] in corner and initial[1] in box and final[1] not in box,
                "wrong end positions")
        require(initial[1] == records[0][1][1], "wrong inward pair")
        require(all(initial[::-1] not in pair for pair in records), "hidden end not blocked")
    else:
        raise ValueError("unknown path convention")
    print(style, dims, "verified,", len(labels), "distinct pieces,", len(box), "cubes")


# Each line gives the path number, the three cubes, then the entry and exit.
# Coordinates start at 1. A suffix identifies the direction out of the cube.

OPEN = """
01 613 513 614 614+X 513-Z
02 522 422 512 512+Z 422-Z
03 411 511 421 421+Z 421-X
04 331 231 321 321+X 321-Y
05 312 412 311 311+Y 312+Z
06 323 223 313 313-Z 223-X
07 113 213 123 123+X 113-Z
08 112 122 111 112+Z 122+X
09 222 322 212 222-X 322+Y
10 332 432 342 332-Y 332+Z
11 233 333 243 333-Z 243+Y
12 153 253 152 253-Y 153+Y
13 263 163 262 163-Y 263+X
14 353 453 363 363-X 353+Z
15 364 264 354 354-Z 354-Y
16 344 244 343 344+Y 244+Y
17 154 254 164 254-Y 154-Y
18 134 234 144 144+Y 134-Y
19 114 214 124 124+Y 214+Y
20 324 224 314 224-Y 324+X
21 414 514 424 424-X 424-Z
22 423 523 413 423+Z 423+Y
23 434 334 433 433-Y 433+Y
24 444 454 443 443-Y 454+Y
25 564 464 554 464-Y 564-Z
26 463 563 462 563+Z 462+X
27 561 461 562 562-X 562+X
28 662 652 663 662-X 663+Z
29 654 664 653 664-Z 653-X
30 543 553 544 553+X 543-Z
31 542 642 552 542+Z 642+Z
32 644 634 643 643-Z 634-Y
33 524 624 534 624+Y 534-Z
34 633 533 632 533+Z 632-Y
35 622 612 623 622+Y 622-Z
36 621 521 611 621+Z 521+Y
37 531 431 532 531-Y 531+Y
38 641 541 631 541-Y 641+Y
39 651 551 661 651-Y 551-X
40 351 451 341 451+X 451+Z
41 442 452 441 452-Z 452-X
42 362 352 361 352+X 361-X
43 161 261 162 261+X 161-Y
44 141 241 151 151+Y 151+X
45 252 242 251 251-X 242-X
46 143 133 142 142+X 142-Y
47 132 232 131 132+Y 131-Y
48 221 121 211 121+Y 211-Z
"""

CIRCUIT = """
01 132 122 133 132+Y 132-Z
02 131 231 121 131+Z 121+X
03 321 221 331 221-X 221-Y
04 111 211 112 211+Y 112+X
05 212 312 222 212-X 312+Z
06 313 413 323 313-Z 323+Y
07 233 333 232 333-Y 233+Y
08 343 243 344 243-Y 344+Y
09 364 464 354 354-Y 354-Z
10 352 252 353 353+Z 352-Z
11 251 351 261 351+Z 351-Y
12 441 341 442 341+Y 442+Z
13 543 443 544 443-Z 544-X
14 434 334 444 444+X 334-Y
15 314 214 324 324+Y 214-X
16 124 114 123 114+X 114-Z
17 213 113 223 113+Z 223+Z
18 234 134 224 224-Z 134+Y
19 144 244 143 144-Y 144+Y
20 254 154 253 154-Y 254+Y
21 263 363 264 264-Y 263-X
22 163 153 164 163+X 163-Z
23 162 152 161 162+Z 162+X
24 362 262 361 262-X 361+X
25 461 561 451 461-X 561-Y
26 541 641 551 551+Y 641+Y
27 651 661 652 651-Y 652-Y
28 632 642 631 642+Y 642-X
29 552 452 542 542+X 552+Z
30 554 454 553 553-Z 553-X
31 463 453 462 453+X 463+X
32 562 662 563 563-X 563+X
33 664 564 663 663-X 663-Y
34 653 643 654 653+Y 654-Y
35 634 644 633 644+Y 633-X
36 523 533 522 533+X 522-Y
37 511 611 512 512+Y 511-X
38 411 311 421 411+X 421+Y
39 531 431 532 431-Y 531-Y
40 621 521 622 521+Y 622-Y
41 613 623 612 612+Y 613-X
42 514 614 513 513+X 614+Y
43 524 624 534 624-Y 524-X
44 424 414 423 424+X 423-Z
45 422 322 412 422+Z 322+Y
46 432 332 433 332-Y 332+Y
47 242 342 241 342-Y 242-X
48 141 151 142 142+X 142-Y
"""

HIDDEN = """
01 671 571 661 571-Y 661-X
02 562 462 561 561+X 462+Z
03 463 363 473 463-Z 463-Y
04 453 353 443 453+Y 453+X
05 563 663 553 553-X 563+Y
06 573 673 572 573-Y 572+X
07 772 672 771 672-X 772-Y
08 763 773 762 762+Y 762-Z
09 751 651 761 761+Z 751-Y
10 741 641 731 741+Y 731-X
11 531 631 541 631+X 541+Z
12 442 542 432 542-Z 432-Y
13 421 321 422 422+Y 321+Y
14 431 331 441 331-Y 331+Z
15 333 343 332 332-Z 333-X
16 133 233 123 233+X 123-Y
17 112 212 113 113+Y 212-Z
18 311 211 312 211+Z 211+Y
19 231 131 221 221-Y 131+Y
20 141 241 142 141-Y 142+X
21 232 132 242 242-X 132-Y
22 121 111 122 122+Y 122+X
23 223 213 222 222-X 223+X
24 323 313 322 323-X 323+X
25 413 423 412 423-X 423+X
26 533 433 523 523-X 533+X
27 633 733 623 633-X 623-Y
28 613 513 612 613+Y 612+X
29 711 721 712 712-X 721+Z
30 723 713 722 722-Z 722-X
31 621 611 622 622+X 611-X
32 511 411 512 511+X 511+Y
33 522 532 521 521-Y 532+X
34 732 632 742 632-X 742-X
35 643 543 642 642+X 643+X
36 753 743 752 743-X 753-X
37 652 662 653 653+X 652-X
38 552 452 551 552+X 452-X
39 342 352 341 352+X 341+Y
40 451 351 461 351-Y 351-X
41 251 151 261 251+X 151+Z
42 153 143 152 152-Z 152+X
43 253 243 252 252-X 253+Y
44 163 263 173 263-Y 163-Z
45 162 172 161 162+Z 172+X
46 271 171 272 272-X 272+X
47 373 273 372 372-X 372-Y
48 362 262 361 362+Y 361+Y
49 471 371 472 371-Y 472+Y
"""

if __name__ == '__main__':
    catalog(True)
    check(OPEN, (6, 6, 4), 'open')
    check(CIRCUIT, (6, 6, 4), 'circuit')
    check(HIDDEN, (7, 7, 3), 'hidden')
