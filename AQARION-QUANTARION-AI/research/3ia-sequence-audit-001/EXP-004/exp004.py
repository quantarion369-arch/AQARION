
#!/usr/bin/env python3
"""AQARION EXP-004: prime-mask null-model comparison."""

from itertools import product, permutations
from collections import Counter
from hashlib import sha256
import platform
import sys

OBS = (8, 13, 8, 5, 13, 8)
ALPHABET = (5, 8, 13)

def mask(x):
    return tuple("P" if v in (5, 13) else "C" for v in x)

target = mask(OBS)
all_sequences = list(product(ALPHABET, repeat=6))
fixed_permutations = sorted(set(permutations(OBS)))

all_mask_count = sum(mask(x) == target for x in all_sequences)
fixed_mask_count = sum(mask(x) == target for x in fixed_permutations)

exactly_three_primes = [
    x for x in all_sequences if mask(x).count("P") == 3
]

conditional_mask_count = sum(
    mask(x) == target for x in exactly_three_primes
)

index = {5: 5, 8: 6, 13: 7}
index_sums = Counter(
    sum(index[v] for v in x) for x in fixed_permutations
)

print("AQARION_EXP004")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
print("observed:", OBS)
print("observed_mask:", "".join(target))
print("all_sequences:", len(all_sequences))
print("exact_mask_all:", all_mask_count, "/", len(all_sequences))
print("exactly_three_prime_positions:", len(exactly_three_primes))
print("exact_mask_given_three_primes:",
      conditional_mask_count, "/", len(exactly_three_primes))
print("fixed_multiset:", len(fixed_permutations))
print("exact_mask_fixed_multiset:",
      fixed_mask_count, "/", len(fixed_permutations))
print("fixed_multiset_index_sum_distribution:",
      sorted(index_sums.items()))

assert len(all_sequences) == 729
assert all_mask_count == 8
assert len(exactly_three_primes) == 160
assert conditional_mask_count == 8
assert len(fixed_permutations) == 60
assert fixed_mask_count == 3
assert index_sums == Counter({37: 60})

print("RESULT: ALL ASSERTIONS PASSED")
print("script_sha256:",
      sha256(open(__file__, "rb").read()).hexdigest())

