#!/usr/bin/env python3
"""AQ-FDDS-007: exact spectral audit of partition compression."""

from fractions import Fraction
from itertools import permutations, product
import json
import platform
import sys


def partitions(n):
    """Generate all set partitions as canonical restricted-growth labels."""
    if n == 0:
        yield ()
        return

    labels = [0] * n

    def rec(i, maximum):
        if i == n:
            yield tuple(labels)
            return

        for value in range(maximum + 2):
            labels[i] = value
            yield from rec(i + 1, max(maximum, value))

    yield from rec(1, 0)


def poly_add(a, b):
    size = max(len(a), len(b))
    out = [Fraction(0) for _ in range(size)]
    for i in range(size):
        if i < len(a):
            out[i] += a[i]
        if i < len(b):
            out[i] += b[i]
    return trim(out)


def poly_mul(a, b):
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def trim(p):
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def permutation_sign(p):
    inversions = sum(
        p[i] > p[j]
        for i in range(len(p))
        for j in range(i + 1, len(p))
    )
    return -1 if inversions % 2 else 1


def characteristic_polynomial(A):
    """Return det(lambda I - A), coefficients in ascending order."""
    n = len(A)
    result = [Fraction(0)]

    for p in permutations(range(n)):
        term = [Fraction(1)]
        for i, j in enumerate(p):
            entry = [-Fraction(A[i][j])]
            if i == j:
                entry.append(Fraction(1))
            term = poly_mul(term, entry)

        if permutation_sign(p) == 1:
            result = poly_add(result, term)
        else:
            result = poly_add(
                result, [-x for x in term]
            )

    return trim(result)


def poly_divmod(a, b):
    """Exact polynomial division over Q."""
    a = trim(a[:])
    b = trim(b[:])

    if b == [0]:
        raise ZeroDivisionError

    quotient = [Fraction(0)] * max(1, len(a) - len(b) + 1)

    while a != [0] and len(a) >= len(b):
        shift = len(a) - len(b)
        factor = a[-1] / b[-1]
        quotient[shift] += factor

        for j, value in enumerate(b):
            a[shift + j] -= factor * value

        trim(a)

    return trim(quotient), trim(a)


def full_koopman_matrix(T):
    n = len(T)
    K = [[0] * n for _ in range(n)]
    for x in range(n):
        K[x][T[x]] = 1
    return K


def compressed_matrix(T, labels):
    n = len(T)
    m = max(labels) + 1
    sizes = [0] * m
    counts = [[0] * m for _ in range(m)]

    for x in range(n):
        i = labels[x]
        j = labels[T[x]]
        sizes[i] += 1
        counts[i][j] += 1

    return [
        [
            Fraction(counts[i][j], sizes[i])
            for j in range(m)
        ]
        for i in range(m)
    ]


def forward_invariant(T, labels):
    """Every source block must map into exactly one target block."""
    m = max(labels) + 1

    for i in range(m):
        targets = {
            labels[T[x]]
            for x in range(len(T))
            if labels[x] == i
        }
        if len(targets) != 1:
            return False

    return True


def fmt_poly(p):
    return [
        str(x.numerator) if x.denominator == 1
        else f"{x.numerator}/{x.denominator}"
        for x in p
    ]


def run(max_n):
    totals = {
        "systems": 0,
        "forward_invariant": 0,
        "non_forward_invariant": 0,
        "divisible": 0,
        "nondivisible": 0,
        "invariant_divisible": 0,
        "invariant_nondivisible": 0,
        "noninvariant_divisible": 0,
        "noninvariant_nondivisible": 0,
    }

    first_counterexample = None
    first_invariant_failure = None
    per_n = []

    for n in range(1, max_n + 1):
        counts = {key: 0 for key in totals}

        for T in product(range(n), repeat=n):
            K = full_koopman_matrix(T)
            full_poly = characteristic_polynomial(K)

            for labels in partitions(n):
                counts["systems"] += 1

                invariant = forward_invariant(T, labels)
                C = compressed_matrix(T, labels)
                compressed_poly = characteristic_polynomial(C)

                _, remainder = poly_divmod(
                    full_poly, compressed_poly
                )
                divides = remainder == [0]

                counts[
                    "forward_invariant"
                    if invariant else "non_forward_invariant"
                ] += 1

                counts[
                    "divisible" if divides else "nondivisible"
                ] += 1

                category = (
                    "invariant_" if invariant else "noninvariant_"
                ) + ("divisible" if divides else "nondivisible")

                counts[category] += 1

                if invariant and not divides:
                    first_invariant_failure = {
                        "n": n,
                        "T": T,
                        "labels": labels,
                        "full_poly": fmt_poly(full_poly),
                        "compressed_poly": fmt_poly(compressed_poly),
                    }

                if not invariant and not divides:
                    if first_counterexample is None:
                        first_counterexample = {
                            "n": n,
                            "T": T,
                            "labels": labels,
                            "full_poly": fmt_poly(full_poly),
                            "compressed_poly": fmt_poly(compressed_poly),
                        }

        for key in totals:
            totals[key] += counts[key]

        per_n.append({"n": n, **counts})
        print("N_SUMMARY:", json.dumps({"n": n, **counts}))

    assert first_invariant_failure is None, (
        "THEOREM-CHECK FAILURE: invariant partition did not divide"
    )

    assert totals["systems"] > 0

    report = {
        "experiment": "AQ-FDDS-007",
        "max_n": max_n,
        "arithmetic": "exact rational",
        "polynomial_order": "ascending powers of lambda",
        "totals": totals,
        "per_n": per_n,
        "first_noninvariant_nondivisible": first_counterexample,
        "invariant_divisibility_failure": first_invariant_failure,
    }

    with open("results/aq_fdds007_report.json", "w") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

    print("REPORT: results/aq_fdds007_report.json")
    print("STATUS: PASS")


def main():
    max_n = 4

    if len(sys.argv) == 3 and sys.argv[1] == "--max-n":
        max_n = int(sys.argv[2])

    if not 1 <= max_n <= 4:
        raise SystemExit("--max-n must be between 1 and 4")

    print("AQARION_AQ_FDDS_007")
    print("python:", sys.version.replace("\n", " "))
    print("platform:", platform.platform())
    print("max_n:", max_n)
    print("arithmetic: exact rational")

    run(max_n)


if __name__ == "__main__":
    main(
)
