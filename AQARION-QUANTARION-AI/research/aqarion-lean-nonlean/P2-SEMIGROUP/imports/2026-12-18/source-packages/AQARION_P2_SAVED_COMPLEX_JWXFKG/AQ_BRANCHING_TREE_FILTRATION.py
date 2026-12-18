#!/usr/bin/env python3
"""
AQARION — BRANCHING ROOTED-TREE KOOPMAN FILTRATION AUDIT

Exact arithmetic over Q. Standard library only.
No input files, downloads, or output files.

Root 0 is fixed. Every other vertex maps to parent[v],
where parent[v] < v.

Compares:
  1. Fraction exact column rank;
  2. Fraction-free integer row elimination on transpose;
  3. Laminar private-residual rank formula.

Exhaustive default: n <= 6.
"""

from fractions import Fraction
from itertools import product
from math import gcd
from functools import reduce

MAX_N = 6


def parent_encodings(n):
    if n == 1:
        yield (0,)
        return
    for tail in product(*[range(i) for i in range(1, n)]):
        yield (0,) + tail


def depths_of(parent):
    depth = [0] * len(parent)
    for v in range(1, len(parent)):
        depth[v] = depth[parent[v]] + 1
    return depth


def raw_columns(parent, dictionary, k):
    """Raw columns U^j e_v as integer bitmasks."""
    n = len(parent)
    columns = []

    for v in dictionary:
        current = list(range(n))

        for _ in range(k + 1):
            mask = 0
            for x, y in enumerate(current):
                if y == v:
                    mask |= 1 << x

            columns.append(mask)
            current = [parent[y] for y in current]

    return columns


def fraction_column_rank(n, columns):
    """Exact Gaussian column rank over Fraction."""
    m = len(columns)
    if not m:
        return 0

    A = [
        [Fraction((columns[j] >> i) & 1) for j in range(m)]
        for i in range(n)
    ]

    rank = 0

    for col in range(m):
        pivot = next(
            (i for i in range(rank, n) if A[i][col] != 0),
            None
        )

        if pivot is None:
            continue

        A[rank], A[pivot] = A[pivot], A[rank]
        p = A[rank][col]
        A[rank] = [z / p for z in A[rank]]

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


def fraction_free_row_rank(n, columns):
    """
    Exact fraction-free row elimination on the transpose.
    Computes rank over Q, not rank over the ring Z.
    """
    A = [
        [(mask >> i) & 1 for i in range(n)]
        for mask in columns
    ]

    m = len(A)
    if not m:
        return 0

    rank = 0

    for col in range(n):
        pivot = next(
            (i for i in range(rank, m) if A[i][col] != 0),
            None
        )

        if pivot is None:
            continue

        A[rank], A[pivot] = A[pivot], A[rank]
        p = A[rank][col]

        for i in range(rank + 1, m):
            q = A[i][col]

            if q:
                A[i] = [
                    p * A[i][j] - q * A[rank][j]
                    for j in range(n)
                ]

                g = reduce(gcd, (abs(z) for z in A[i]), 0)

                if g > 1:
                    A[i] = [z // g for z in A[i]]

        rank += 1

        if rank == m:
            break

    return rank


def transformed_supports(parent, dictionary, k):
    """
    Column-equivalent laminar support family.

    Root:
      {root}, then depth layers L_j.

    Nonroot v:
      S(v,j) = {x : F^j(x)=v}.
    """
    n = len(parent)
    depth = depths_of(parent)
    supports = []

    for v in dictionary:

        if v == 0:
            for j in range(k + 1):
                mask = 0

                if j == 0:
                    mask = 1
                else:
                    for x in range(1, n):
                        if depth[x] == j:
                            mask |= 1 << x

                if mask:
                    supports.append(mask)

        else:
            current = list(range(n))

            for _ in range(k + 1):
                mask = 0

                for x, y in enumerate(current):
                    if y == v:
                        mask |= 1 << x

                if mask:
                    supports.append(mask)

                current = [parent[y] for y in current]

    return supports


def subset(A, B):
    return (A & B) == A


def laminar_residual_rank(supports):
    """Number of nonempty private residuals in a laminar family."""
    sets = sorted(
        set(s for s in supports if s),
        key=lambda z: (z.bit_count(), z)
    )

    # Verify laminarity.
    for i, A in enumerate(sets):
        for B in sets[i + 1:]:
            intersection = A & B

            if intersection and intersection != A and intersection != B:
                raise AssertionError(
                    "LAMINARITY FAILURE: %r crosses %r" % (A, B)
                )

    rank = 0

    for A in sets:
        proper = [
            B for B in sets
            if B != A and subset(B, A)
        ]

        children = []

        for B in proper:
            has_intermediate = any(
                C != B and subset(B, C) and subset(C, A)
                for C in proper
            )

            if not has_intermediate:
                children.append(B)

        covered = 0

        for B in children:
            covered |= B

        residual = A & ~covered

        if residual:
            rank += 1

    return rank


def filtration(parent, dictionary):
    n = len(parent)
    dimensions = []

    for k in range(n + 1):
        columns = raw_columns(parent, dictionary, k)

        rank_col = fraction_column_rank(n, columns)
        rank_row = fraction_free_row_rank(n, columns)

        rank_lam = laminar_residual_rank(
            transformed_supports(parent, dictionary, k)
        )

        if not (rank_col == rank_row == rank_lam):
            raise AssertionError(
                "RANK MISMATCH: n=%d parent=%r D=%r k=%d ranks=%r"
                % (n, parent, dictionary, k,
                   (rank_col, rank_row, rank_lam))
            )

        dimensions.append(rank_col)

    defects = [
        dimensions[k + 1] - dimensions[k]
        for k in range(len(dimensions) - 1)
    ]

    if any(r < 0 for r in defects):
        raise AssertionError("Negative defect")

    if any(
        defects[i + 1] > defects[i]
        for i in range(len(defects) - 1)
    ):
        raise AssertionError("Defects are not nonincreasing")

    if dimensions[-1] != dimensions[-2]:
        raise AssertionError("No stabilization by stage n")

    return dimensions, defects


def five_state_regression():
    # c=0, a=1, b=2, a2=3, b2=4
    parent = (0, 0, 0, 1, 2)

    cases = [
        ((0,),      [1, 2, 3, 3, 3, 3]),
        ((0, 1),    [2, 4, 5, 5, 5, 5]),
        ((0, 1, 2), [3, 5, 5, 5, 5, 5]),
        ((1, 2),    [2, 4, 4, 4, 4, 4]),
    ]

    print("\n=== FIVE-STATE REGRESSION ===")

    for dictionary, expected in cases:
        dims, defects = filtration(parent, dictionary)
        shown = dims[:6]

        if shown != expected:
            raise AssertionError(
                "Regression failure: %r got %r expected %r"
                % (dictionary, shown, expected)
            )

        print(
            "D=%-10r dimensions=%r defects=%r"
            % (dictionary, shown, defects[:5])
        )

    print("FIVE-STATE REGRESSION PASS")


def main():
    print("=== AQARION BRANCHING TREE FILTRATION ===")
    print("Exact Q column rank")
    print("Fraction-free integer row rank")
    print("Laminar private-residual formula")
    print("No packages, downloads, inputs, or output files.")
    print("MAX_N =", MAX_N)

    total_encodings = 0
    total_dictionaries = 0
    total_stages = 0

    for n in range(1, MAX_N + 1):
        encodings = 0
        dictionaries = 0
        stages = 0

        for parent in parent_encodings(n):
            encodings += 1

            for bits in range(1, 1 << n):
                dictionary = tuple(
                    v for v in range(n)
                    if (bits >> v) & 1
                )

                dictionaries += 1
                filtration(parent, dictionary)
                stages += n + 1

        total_encodings += encodings
        total_dictionaries += dictionaries
        total_stages += stages

        print(
            "ROOTED TREES n=%d encodings=%d dictionaries=%d "
            "stages=%d: FULL FILTRATION PASS"
            % (n, encodings, dictionaries, stages)
        )

    five_state_regression()

    print("\n=== TOTALS ===")
    print("PARENT-BEFORE-CHILD ENCODINGS =", total_encodings)
    print("DICTIONARIES =", total_dictionaries)
    print("FILTRATION STAGES =", total_stages)
    print("Three rank calculations agree at every stage.")
    print("Laminarity checked at every stage.")
    print("Defect monotonicity PASS.")
    print("Stabilization by stage n PASS.")
    print("Arbitrary cycles and multiple cycles NOT tested.")
    print("Minimal memory realization NOT tested.")
    print("Novelty and formal verification NOT claimed.")
    print("FROZEN / EXACT / NO PROMOTION")


if __name__ == "__main__":
    main()
