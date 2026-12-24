#!/usr/bin/env python3
"""AQARION EXP-006: exhaustive modular ordering comparison."""

from itertools import permutations
from collections import Counter
from hashlib import sha256
import platform
import sys

OBS = (8, 13, 8, 5, 13, 8)
MODULI = (5, 8, 13, 31, 37, 55)

EXPECTED = {
    5: {
        4: 20,
        8: 40,
    },
    8: {
        9: 6,
        18: 12,
        27: 24,
        36: 12,
        45: 6,
    },
    13: {
        34: 4,
        43: 4,
        50: 2,
        59: 10,
        68: 4,
        75: 4,
        84: 16,
        93: 4,
        100: 6,
        109: 6,
    },
    31: {
        34: 2,
        43: 4,
        59: 4,
        68: 4,
        73: 2,
        84: 4,
        89: 2,
        93: 4,
        98: 6,
        109: 2,
        114: 2,
        123: 12,
        139: 4,
        148: 4,
        153: 2,
        178: 2,
    },
    37: {
        34: 2,
        43: 4,
        59: 4,
        68: 4,
        73: 2,
        84: 4,
        89: 2,
        93: 4,
        98: 6,
        109: 2,
        114: 2,
        123: 12,
        139: 4,
        148: 4,
        153: 2,
        178: 2,
    },
    55: {
        34: 2,
        43: 4,
        59: 4,
        68: 4,
        73: 2,
        84: 4,
        89: 2,
        93: 4,
        98: 6,
        109: 2,
        114: 2,
        123: 12,
        139: 4,
        148: 4,
        153: 2,
        178: 2,
    },
}


def modular_energy(sequence, modulus):
    residues = [value % modulus for value in sequence]
    energy = 0

    for a, b in zip(residues, residues[1:]):
        forward = (b - a) % modulus
        shortest = min(forward, modulus - forward)
        energy += shortest ** 2

    return energy


arrangements = sorted(set(permutations(OBS)))

print("AQARION_EXP006")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
print("observed:", OBS)
print("fixed_multiset_permutations:", len(arrangements))
print("statistic: linear adjacent modular squared-distance energy")

assert len(arrangements) == 60

for modulus in MODULI:
    observed_energy = modular_energy(OBS, modulus)

    distribution = Counter(
        modular_energy(sequence, modulus)
        for sequence in arrangements
    )

    expected_distribution = EXPECTED[modulus]
    assert dict(sorted(distribution.items())) == expected_distribution

    equal_count = distribution[observed_energy]

    lower_or_equal = sum(
        count for value, count in distribution.items()
        if value <= observed_energy
    )

    higher_or_equal = sum(
        count for value, count in distribution.items()
        if value >= observed_energy
    )

    print()
    print("modulus:", modulus)
    print("observed_energy:", observed_energy)
    print("equal_energy:", equal_count, "/ 60")
    print("lower_or_equal:", lower_or_equal, "/ 60")
    print("higher_or_equal:", higher_or_equal, "/ 60")
    print("full_distribution:", sorted(distribution.items()))
    print("FULL_DISTRIBUTION_ASSERTION: PASSED")

print()
print("RESULT: ALL ASSERTIONS PASSED")
print(
    "script_sha256:",
    sha256(open(__file__, "rb").read()).hexdigest()
)
