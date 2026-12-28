"""First block passing two necessary tests for the 9 by 9 prime puzzle."""
from math import isqrt
def first():
    p = [k for k in range(2, 3000) if all(k % d for d in range(2,isqrt(k)+1))]
    assert [sum(p[i:i+81]) for i in (0, 1)] == [15116, 15535]
    for i in range(len(p)-80):
        w = p[i:i+81]
        count = sum(q % 3 == 1 for q in w)
        if sum(w) % 9 == count % 9 == 0:
            return (i+1, w[0], w[-1], sum(w), count)
if __name__ == "__main__":
    a = first()
    print("First rank, endpoints, sum and number leaving remainder 1 modulo 3")
    print(*a)
    assert a == (349, 2351, 2971, 215865, 36)
