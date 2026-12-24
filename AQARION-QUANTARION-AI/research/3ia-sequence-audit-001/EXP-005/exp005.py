#!/usr/bin/env python3
"""AQARION EXP-005: Fibonacci modular periods and ranks."""

from hashlib import sha256
import platform
import sys

MODULI = (5, 8, 13, 31, 37, 55)

EXPECTED = {
    5:  (20, 5),
    8:  (12, 6),
    13: (28, 7),
    31: (30, 30),
    37: (76, 19),
    55: (20, 10),
}

def fibonacci_modular_properties(m):
    # State begins at (F0, F1) = (0, 1).
    a, b = 0, 1
    period = None
    rank = None

    for k in range(1, 10 * m * m + 1):
        a, b = b, (a + b) % m

        if a == 0 and rank is None:
            rank = k

        if (a, b) == (0, 1):
            period = k
            break

    if period is None or rank is None:
        raise RuntimeError(f"Search bound insufficient for modulus {m}")

    return period, rank

print("AQARION_EXP005")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())

results = {}

for m in MODULI:
    result = fibonacci_modular_properties(m)
    results[m] = result
    print(
        f"modulus={m} "
        f"pisano_period={result[0]} "
        f"rank_of_apparition={result[1]}"
    )

print("expected:", EXPECTED)

assert results == EXPECTED
assert results[5][1] == 5
assert results[8][1] == 6
assert results[13][1] == 7
assert results[55][1] == 10

print("RESULT: ALL ASSERTIONS PASSED")
print(
    "script_sha256:",
    sha256(open(__file__, "rb").read()).hexdigest()
)
