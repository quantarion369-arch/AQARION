
#!/usr/bin/env python3
"""AQARION EXP-002: period-three and circular autocorrelation."""

from itertools import permutations
from collections import Counter
from hashlib import sha256
import platform
import sys

OBS = (8, 13, 8, 5, 13, 8)
PERMS = sorted(set(permutations(OBS)))

def lag3_abs(x):
    return sum(abs(x[i] - x[i+3]) for i in range(3))

def lag3_sq(x):
    return sum((x[i] - x[i+3])**2 for i in range(3))

def circular_product(x, lag):
    return sum(x[i] * x[(i+lag) % 6] for i in range(6))

def upper_tail(values, observed):
    return sum(v >= observed for v in values)

def lower_tail(values, observed):
    return sum(v <= observed for v in values)

print("AQARION_EXP002")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
print("observed:", OBS)
print("fixed_multiset_permutations:", len(PERMS))

d1 = [lag3_abs(x) for x in PERMS]
d2 = [lag3_sq(x) for x in PERMS]

print("observed_lag3_absolute:", lag3_abs(OBS))
print("lag3_absolute_distribution:", sorted(Counter(d1).items()))
print("observed_lag3_squared:", lag3_sq(OBS))
print("lag3_squared_distribution:", sorted(Counter(d2).items()))
print("lag3_abs_lower_tail:",
      lower_tail(d1, lag3_abs(OBS)), "/", len(PERMS))

for lag in (1, 2, 3):
    values = [circular_product(x, lag) for x in PERMS]
    observed = circular_product(OBS, lag)
    print(f"lag{lag}_observed_product:", observed)
    print(f"lag{lag}_distribution:",
          sorted(Counter(values).items()))
    print(f"lag{lag}_upper_tail:",
          upper_tail(values, observed), "/", len(PERMS))
    print(f"lag{lag}_lower_tail:",
          lower_tail(values, observed), "/", len(PERMS))

# Exact consistency checks.
assert len(PERMS) == 60
assert lag3_abs(OBS) == 3
assert lag3_sq(OBS) == 9
assert Counter(d1) == Counter({3: 12, 13: 48})
assert Counter(d2) == Counter({9: 12, 59: 24, 89: 24})

expected = {
    1: (481, 54, 30),
    2: (481, 60, 36),
    3: (546, 12, 60),
}
for lag, (value, upper, lower) in expected.items():
    vals = [circular_product(x, lag) for x in PERMS]
    assert circular_product(OBS, lag) == value
    assert upper_tail(vals, value) == upper
    assert lower_tail(vals, value) == lower

print("RESULT: ALL ASSERTIONS PASSED")
print("script_sha256:",
      sha256(open(__file__, "rb").read()).hexdigest())

