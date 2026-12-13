#!/usr/bin/env python3
"""Independent exact combinatorics for two exposed Family-B WOTS+C chains."""
from random import Random
from math import exp

W = 256
L = 16
TARGET_SUM = 2040
Q = 1 << 20
BOTTOM_LEAVES = 1 << 24


def valid_digits(rng):
    while True:
        x = list(rng.randbytes(L))
        if sum(x) == TARGET_SUM:
            return x


def count_targets(lower):
    """Coefficient of x^TARGET_SUM in product_i sum_{v=lower_i}^{255} x^v."""
    dp = [1] + [0] * TARGET_SUM
    for minimum in lower:
        prefix = [0]
        for value in dp:
            prefix.append(prefix[-1] + value)
        dp = [
            prefix[j - minimum + 1] - prefix[max(0, j - W + 1)]
            if j >= minimum else 0
            for j in range(TARGET_SUM + 1)
        ]
    return dp[TARGET_SUM]


rng = Random(3874)
best = None
for i in range(1000):
    a, b = valid_digits(rng), valid_digits(rng)
    lower = [min(x, y) for x, y in zip(a, b)]
    score = sum(lower)
    if best is None or score < best[0]:
        best = (score, i, a, b, lower)

score, index, a, b, lower = best
count = count_targets(lower)
all_valid = count_targets([0] * L)
space = W ** L
print('first 1000 independent valid pairs, seed 3874')
print('best pair ordinal:', index)
print('a:', bytes(a).hex(), 'sum:', sum(a))
print('b:', bytes(b).hex(), 'sum:', sum(b))
print('minimum:', bytes(lower).hex(), 'sum:', score)
print('compatible target count:', count)
print('all valid target count:', all_valid)
print('P(compatible | sum target):', count / all_valid)
print('P(compatible per uniform 16-byte trial):', count / space)
print('mean uniform trials for WOTS-compatible digest:', space / count)
print('expected colliding pairs at q=2^20:', Q * (Q - 1) / (2 * BOTTOM_LEAVES))
fraction_repeated = 1 - exp(-Q / BOTTOM_LEAVES) * (1 + Q / BOTTOM_LEAVES)
print('Poisson-approx fraction of bottom leaves with >=2 observations:', fraction_repeated)
print('mean uniform bottom-index trials to hit any repeated leaf:', 1 / fraction_repeated)
