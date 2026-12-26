"""Can You Find 55. Manas Agarwal with OpenAI Codex. Run without -O."""

if not __debug__:
    raise SystemExit("Assertions are required.")
examples = [
    (
        791931197915573395515793115375193973,
        313577511115997539971313795551595933935755593535159113391177711375359351,
    ),
    (
        595971733755139393151151351953551519733,
        177591153717553377577977753713395599397115317559975913175951935351533719955511,
    ),
    (
        55711959139337397955151355157753555119377,
        1551911195571599911751531371799313119775959753199119551151197957913737519137993753,
    ),
    (
        791397951973313351913957773999997973911377,
        313155359193777393359317551151111375159713717395911597791555153175737517553111973753,
    ),
    (
        15199559975957931377379515311535555793191173,
        115513311731371135735373117575999597313111793135157575539155119397117771999911359153551,
    ),
    (
        1995551713171733133753397139533399131595775137,
        1991113319971319533755195915979555753717773915137911331757979597373395133791379519731571953,
    ),
]
for n, t in examples:
    a, b = str(n), str(t)
    assert n % 2 == 1
    assert all(set(x) == set("13579") for x in (a, b))
    assert 2 * t == n * n + n and 8 * t + 1 == (2 * n + 1) ** 2
    # Cross-check the whole decimal result by long multiplication.
    left = [int(c) for c in reversed(a)]
    right = [int(c) for c in str((n + 1) // 2)[::-1]]
    out = [0] * (len(left) + len(right) + 2)
    for i, u in enumerate(left):
        for j, v in enumerate(right):
            out[i + j] += u * v
    for i in range(len(out) - 1):
        q, out[i] = divmod(out[i], 10)
        out[i + 1] += q
    assert "".join(str(v) for v in out[::-1]).lstrip("0") == b
    print(len(a), n, len(b), t)
