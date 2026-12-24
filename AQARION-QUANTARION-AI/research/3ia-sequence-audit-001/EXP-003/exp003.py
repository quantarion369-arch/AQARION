
#!/usr/bin/env python3
"""AQARION EXP-003: Fibonacci indices and prime structure."""

from itertools import permutations
from collections import Counter
from hashlib import sha256
import platform
import sys

S = (8, 13, 8, 5, 13, 8)

def fibonacci_table(limit):
    f = [0, 1, 1]
    while len(f) <= limit:
        f.append(f[-1] + f[-2])
    return f

def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d*d <= n:
        if n % d == 0:
            return False
        d += 1
    return True

F = fibonacci_table(20)
index = {F[i]: i for i in range(2, len(F))}
indices = tuple(index[x] for x in S)

prime_mask = tuple(is_prime(x) for x in S)
prime_values = [x for x in S if is_prime(x)]

perms = sorted(set(permutations(S)))

def prime_mask_of(x):
    return tuple(is_prime(v) for v in x)

observed_mask_count = sum(
    prime_mask_of(x) == prime_mask for x in perms
)

index_sums = Counter(
    sum(index[v] for v in x) for x in perms
)

print("AQARION_EXP003")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
print("sequence:", S)
print("fibonacci_indices:", indices)
print("fibonacci_values:", [F[i] for i in indices])
print("prime_mask:", prime_mask)
print("prime_values:", prime_values)
print("prime_count:", len(prime_values))
print("prime_sum:", sum(prime_values))
print("sequence_sum:", sum(S))
print("index_sum:", sum(indices))
print("index_sum_is_prime:", is_prime(sum(indices)))
print("prime_mask_permutations:",
      observed_mask_count, "/", len(perms))
print("index_sum_distribution:",
      sorted(index_sums.items()))

assert tuple(F[i] for i in indices) == S
assert indices == (6, 7, 6, 5, 7, 6)
assert sum(indices) == 37
assert is_prime(37)
assert prime_values == [13, 5, 13]
assert len(perms) == 60
assert observed_mask_count == 3

print("RESULT: ALL ASSERTIONS PASSED")
print("script_sha256:",
      sha256(open(__file__, "rb").read()).hexdigest())

