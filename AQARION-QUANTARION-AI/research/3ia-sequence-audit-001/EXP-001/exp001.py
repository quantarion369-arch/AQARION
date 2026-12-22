
#!/usr/bin/env python3
"""AQARION EXP-001: exact finite-null tests for 8,13,8,5,13,8."""

from itertools import product, permutations
from collections import Counter
from hashlib import sha256
import platform
import sys

OBS = (8, 13, 8, 5, 13, 8)
ALPHABET = (5, 8, 13)
FIBONACCI = {1, 2, 3, 5, 8, 13, 21, 34, 55}

def adjacent_changes_are_fibonacci(x):
    return all(abs(b - a) in FIBONACCI
               for a, b in zip(x, x[1:]))

def no_adjacent_equal(x):
    return all(a != b for a, b in zip(x, x[1:]))

def returns_to_start(x):
    return x[0] == x[-1]

assert sum(OBS) == 55
assert all(abs(b-a) in FIBONACCI
           for a, b in zip(OBS, OBS[1:]))
assert no_adjacent_equal(OBS)
assert returns_to_start(OBS)

# Null A: independent uniform draws from {5, 8, 13}.
all_sequences = list(product(ALPHABET, repeat=6))

n_all = len(all_sequences)
n_sum55 = sum(sum(x) == 55 for x in all_sequences)
n_no_repeat = sum(no_adjacent_equal(x) for x in all_sequences)
n_joint = sum(
    sum(x) == 55 and no_adjacent_equal(x)
    for x in all_sequences
)
n_joint_return = sum(
    sum(x) == 55 and no_adjacent_equal(x)
    and returns_to_start(x)
    for x in all_sequences
)

# Null B: preserve the exact observed multiset.
fixed = sorted(set(permutations(OBS)))
n_fixed = len(fixed)
f_no_repeat = sum(no_adjacent_equal(x) for x in fixed)
f_return = sum(
    no_adjacent_equal(x) and returns_to_start(x)
    for x in fixed
)

# The Fibonacci-difference condition is equivalent to
# no adjacent equality for this particular alphabet.
equivalence = all(
    adjacent_changes_are_fibonacci(x) == no_adjacent_equal(x)
    for x in all_sequences
)
assert equivalence

print("AQARION_EXP001")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
print("observed:", OBS)
print("alphabet:", ALPHABET)
print("all_sequences:", n_all)
print("sum_55:", n_sum55, "/", n_all)
print("no_adjacent_equal:", n_no_repeat, "/", n_all)
print("sum55_and_no_adjacent_equal:",
      n_joint, "/", n_all)
print("sum55_no_repeat_and_return:",
      n_joint_return, "/", n_all)
print("fixed_multiset_permutations:", n_fixed)
print("fixed_multiset_no_repeat:",
      f_no_repeat, "/", n_fixed)
print("fixed_multiset_no_repeat_and_return:",
      f_return, "/", n_fixed)
print("fibonacci_difference_equivalence:", equivalence)

source = open(__file__, "rb").read()
print("script_sha256:", sha256(source).hexdigest())

assert (n_all, n_sum55, n_no_repeat) == (729, 60, 96)
assert (n_joint, n_joint_return) == (10, 4)
assert (n_fixed, f_no_repeat, f_return) == (60, 10, 4)

print("RESULT: ALL ASSERTIONS PASSED")

