#!/usr/bin/env python3
"""
AQARION — CYCLIC BRANCHING FILTRATION AUDIT

One directed cycle with arbitrary attached rooted trees.
All nonempty dictionaries of singleton-state indicators.

Exact Q column rank versus fraction-free integer row rank.
Checks filtration monotonicity, stabilization, and support laminarity.

Standard library only. No files read or written.
"""

from fractions import Fraction
from itertools import product
from math import gcd
from functools import reduce

MAX_N = 6


def graph_encodings(n, p):
    """
    Cycle: 0 -> 1 -> ... -> p-1 -> 0.
    Every transient vertex i has parent in {0,...,i-1}.
    This gives all topologically ordered attached rooted forests.
    """
    cycle = [(i + 1) % p for i in range(p)]

    choices = [range(i) for i in range(p, n)]

    for tail in product(*choices):
        yield tuple(cycle) + tuple(tail)


def all_graphs(n):
    for p in range(1, n + 1):
        for F in graph_encodings(n, p):
            yield p, F


def pullback_columns(F, dictionary, k):
    """Columns U^j e_v, represented by integer bitmasks."""
    n = len(F)
    columns = []

    for v in dictionary:
        current = list(range(n))

        for j in range(k + 1):
            mask = 0

            for x in range(n):
                if current[x] == v:
                    mask |= 1 << x

            columns.append(mask)
            current = [F[y] for y in current]

    return columns


def rank_fraction_columns(n, columns):
    """Exact Gaussian rank over Q."""
    m = len(columns)

    A = [
        [Fraction((columns[j] >> i) & 1) for j in range(m)]
        for i in range(n)
    ]

    rank = 0

    for col in range(m):
        pivot = next(
            (i for i in range(rank, n) if A[i][col]),
            None
        )

        if pivot is None:
            continue

        A[rank], A[pivot] = A[pivot], A[rank]

        q = A[rank][col]
        A[rank] = [x / q for x in A[rank]]

        for i in range(rank + 1, n):
            q = A[i][col]

            if q:
                A[i] = [
                    A[i][j] - q * A[rank][j]
                    for j in range(m)
                ]

        rank += 1

        if rank == n:
            break

    return rank


def rank_fraction_free_rows(n, columns):
    """Fraction-free elimination on the transposed incidence matrix."""
    A = [
        [(mask >> i) & 1 for i in range(n)]
        for mask in columns
    ]

    m = len(A)
    rank = 0

    for col in range(n):
        pivot = next(
            (i for i in range(rank, m) if A[i][col]),
            None
        )

        if pivot is None:
            continue

        A[rank], A[pivot] = A[pivot], A[rank]
        q = A[rank][col]

        for i in range(rank + 1, m):
            t = A[i][col]

            if t:
                A[i] = [
                    q * A[i][j] - t * A[rank][j]
                    for j in range(n)
                ]

                g = reduce(gcd, (abs(x) for x in A[i]), 0)

                if g > 1:
                    A[i] = [x // g for x in A[i]]

        rank += 1

        if rank == m:
            break

    return rank


def crossing_pair(columns):
    """
    Return one pair of crossing supports, or None.
    Crossing means intersection nonempty and neither contains the other.
    """
    sets = sorted(set(x for x in columns if x))

    for i, A in enumerate(sets):
        for B in sets[i + 1:]:
            intersection = A & B

            if intersection and intersection != A and intersection != B:
                return A, B

    return None


def vertices(mask, n):
    return tuple(i for i in range(n) if (mask >> i) & 1)


def audit_dictionary(F, p, dictionary):
    n = len(F)
    dimensions = []
    first_crossing = None

    for k in range(n + 1):
        columns = pullback_columns(F, dictionary, k)

        r1 = rank_fraction_columns(n, columns)
        r2 = rank_fraction_free_rows(n, columns)

        if r1 != r2:
            raise AssertionError(
                "RANK MISMATCH F=%r p=%d D=%r k=%d: %d != %d"
                % (F, p, dictionary, k, r1, r2)
            )

        dimensions.append(r1)

        pair = crossing_pair(columns)

        if pair and first_crossing is None:
            first_crossing = (k, pair)

    defects = [
        dimensions[i + 1] - dimensions[i]
        for i in range(len(dimensions) - 1)
    ]

    if any(x < 0 for x in defects):
        raise AssertionError("Negative filtration defect")

    if any(defects[i + 1] > defects[i]
           for i in range(len(defects) - 1)):
        raise AssertionError("Defect monotonicity failure")

    if dimensions[-1] != dimensions[-2]:
        raise AssertionError("Failure to stabilize by stage n")

    return dimensions, defects, first_crossing


def main():
    print("=== AQARION CYCLIC BRANCHING AUDIT ===")
    print("One cycle plus arbitrary attached rooted trees")
    print("Exact rational column rank")
    print("Fraction-free integer row rank")
    print("Support crossing detection")
    print("No packages, downloads, input files, or output files.")
    print("MAX_N =", MAX_N)

    total_graphs = 0
    total_dictionaries = 0
    total_stages = 0
    crossing_dictionaries = 0
    first_witness = None

    for n in range(1, MAX_N + 1):
        graphs = 0
        dictionaries = 0
        stages = 0
        crossing_count = 0

        for p, F in all_graphs(n):
            graphs += 1
            total_graphs += 1

            for bits in range(1, 1 << n):
                D = tuple(
                    v for v in range(n)
                    if bits & (1 << v)
                )

                dimensions, defects, crossing = audit_dictionary(
                    F, p, D
                )

                dictionaries += 1
                total_dictionaries += 1

                stages += n + 1
                total_stages += n + 1

                if crossing:
                    crossing_count += 1
                    crossing_dictionaries += 1

                    if first_witness is None:
                        k, (A, B) = crossing
                        first_witness = (
                            n, p, F, D, k, A, B
                        )

        print(
            "n=%d graphs=%d dictionaries=%d stages=%d "
            "crossing-dictionaries=%d: PASS"
            % (n, graphs, dictionaries, stages, crossing_count)
        )

    print("\n=== FIRST CROSSING WITNESS ===")

    if first_witness is None:
        print("No crossing support family found.")
    else:
        n, p, F, D, k, A, B = first_witness

        print("n =", n)
        print("cycle length =", p)
        print("F =", F)
        print("dictionary =", D)
        print("stage =", k)
        print("support A =", vertices(A, n))
        print("support B =", vertices(B, n))
        print("intersection =", vertices(A & B, n))

    print("\n=== TOTALS ===")
    print("GRAPH ENCODINGS =", total_graphs)
    print("DICTIONARIES =", total_dictionaries)
    print("FILTRATION STAGES =", total_stages)
    print("DICTIONARIES WITH CROSSING SUPPORTS =",
          crossing_dictionaries)
    print("Exact Q rank agreement: PASS")
    print("Defect monotonicity: PASS")
    print("Stabilization by stage n: PASS")
    print("No arbitrary rank formula assumed.")
    print("No minimal memory theorem claimed.")
    print("No novelty or formal verification claimed.")
    print("FROZEN / EXACT / NO PROMOTION")


if __name__ == "__main__":
    main()
