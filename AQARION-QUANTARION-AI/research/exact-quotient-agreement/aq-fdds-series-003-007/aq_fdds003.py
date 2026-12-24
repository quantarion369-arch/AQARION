#!/usr/bin/env python3
"""
AQARION AQ-FDDS-003
Exact finite deterministic dynamical system audit.

Standard library only.
Exact arithmetic: fractions.Fraction.
"""

import argparse
import csv
import hashlib
import itertools
import json
import platform
import sys
from fractions import Fraction
from pathlib import Path
from datetime import datetime, timezone


OUT = Path("results")
OUT.mkdir(exist_ok=True)


def canonicalize(values):
    """Canonical restricted-growth labels in first-occurrence order."""
    lookup = {}
    result = []
    for value in values:
        if value not in lookup:
            lookup[value] = len(lookup)
        result.append(lookup[value])
    return tuple(result)


def partitions(n):
    """Generate each set partition exactly once."""
    if n < 1:
        return
    labels = [0] * n

    def rec(pos, maximum):
        if pos == n:
            yield canonicalize(labels)
            return
        for value in range(maximum + 2):
            labels[pos] = value
            yield from rec(pos + 1, max(maximum, value))

    labels[0] = 0
    yield from rec(1, 0)


def blocks_from_labels(labels):
    m = max(labels) + 1
    return [
        tuple(x for x, label in enumerate(labels) if label == j)
        for j in range(m)
    ]


def exact_rank(matrix):
    """Gaussian elimination over Q."""
    if not matrix:
        return 0

    a = [[Fraction(v) for v in row] for row in matrix]
    rows = len(a)
    cols = len(a[0])
    rank = 0

    for col in range(cols):
        pivot = None
        for r in range(rank, rows):
            if a[r][col] != 0:
                pivot = r
                break

        if pivot is None:
            continue

        a[rank], a[pivot] = a[pivot], a[rank]
        pivot_value = a[rank][col]

        for c in range(col, cols):
            a[rank][c] /= pivot_value

        for r in range(rows):
            if r == rank:
                continue
            factor = a[r][col]
            if factor:
                for c in range(col, cols):
                    a[r][c] -= factor * a[rank][c]

        rank += 1
        if rank == rows:
            break

    return rank


def rank_of_columns(columns, n):
    if not columns:
        return 0
    matrix = [
        [columns[j][i] for j in range(len(columns))]
        for i in range(n)
    ]
    return exact_rank(matrix)


def validate_map(T):
    n = len(T)
    if n < 1:
        raise ValueError("State space must be nonempty")
    if any(not isinstance(v, int) or v < 0 or v >= n for v in T):
        raise ValueError("T must map every state into range(n)")


def validate_partition(labels):
    n = len(labels)
    if n < 1:
        raise ValueError("Partition must be nonempty")
    if canonicalize(labels) != tuple(labels):
        raise ValueError("Partition labels are not canonical")


def refine(labels, T):
    """
    Refine by current label and next-step current-partition label.
    This computes agreement at times 0 through t+1.
    """
    return canonicalize(
        (labels[x], labels[T[x]])
        for x in range(len(T))
    )


def stable_partition(labels, T):
    current = tuple(labels)
    depth = 0
    n = len(T)
    m = max(current) + 1

    while True:
        nxt = refine(current, T)
        if nxt == current:
            return current, depth

        depth += 1
        current = nxt

        if depth > n - m:
            raise AssertionError("Finite refinement bound violated")


def orbit_map(T, k):
    """Return x -> T^k(x)."""
    result = list(range(len(T)))
    for _ in range(k):
        result = [T[result[x]] for x in range(len(T))]
    return result


def indicator(labels, j):
    return tuple(1 if labels[x] == j else 0
                 for x in range(len(labels)))


def koopman(f, T):
    """(Kf)(x) = f(T(x))."""
    return tuple(f[T[x]] for x in range(len(T)))


def koopman_closure(labels, T):
    """
    Compute span{K^k 1_Bj : k >= 0}.
    Stop when the generated space no longer grows.
    """
    n = len(T)
    m = max(labels) + 1

    frontier = [indicator(labels, j) for j in range(m)]
    columns = list(frontier)
    dimension = rank_of_columns(columns, n)

    for _ in range(n + 1):
        next_frontier = [koopman(f, T) for f in frontier]
        new_columns = columns + next_frontier
        new_dimension = rank_of_columns(new_columns, n)

        if new_dimension == dimension:
            return dimension, columns

        columns = new_columns
        frontier = next_frontier
        dimension = new_dimension

    raise AssertionError("Koopman closure did not stabilize")


def defect_matrix(labels, T, k):
    """
    Matrix columns are (I-P) K^k 1_Bj.
    P is uniform block averaging.
    """
    n = len(T)
    blocks = blocks_from_labels(labels)
    m = len(blocks)
    Tk = orbit_map(T, k)
    columns = []

    for target_j in range(m):
        raw = [
            1 if labels[Tk[x]] == target_j else 0
            for x in range(n)
        ]

        projected = [Fraction(0) for _ in range(n)]

        for block in blocks:
            mean = Fraction(sum(raw[x] for x in block), len(block))
            for x in block:
                projected[x] = Fraction(raw[x]) - mean

        columns.append(tuple(projected))

    return [
        [columns[j][i] for j in range(m)]
        for i in range(n)
    ]


def graph_component_count(labels, T, k):
    """
    Bipartite graph:
      left vertices  = source blocks
      right vertices = target blocks
      edge i--j iff T^k(B_i) intersects B_j.
    Includes isolated vertices on both sides.
    """
    n = len(T)
    m = max(labels) + 1
    Tk = orbit_map(T, k)

    parent = list(range(2 * m))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for x in range(n):
        source = labels[x]
        target = m + labels[Tk[x]]
        union(source, target)

    return len({find(v) for v in range(2 * m)})


def interaction_profile(labels, T, stable, depth):
    """
    d_r = dimension of the span of all products of at most r
    future-observation indicators, including constant 1 at r=0.

    Uses observations k=0,...,depth.
    """
    n = len(T)
    m = max(labels) + 1

    observations = []
    for k in range(depth + 1):
        Tk = orbit_map(T, k)
        for j in range(m):
            observations.append(tuple(
                1 if labels[Tk[x]] == j else 0
                for x in range(n)
            ))

    one = tuple(1 for _ in range(n))
    accumulated = {one}
    profile = [1]
    stable_dimension = len(set(stable))

    for order in range(1, depth + 2):
        for indices in itertools.combinations(
            range(len(observations)), order
        ):
            p = [1] * n
            for index in indices:
                obs = observations[index]
                p = [p[x] * obs[x] for x in range(n)]
                if not any(p):
                    break
            accumulated.add(tuple(p))

        dimension = rank_of_columns(list(accumulated), n)
        profile.append(dimension)

        if dimension == stable_dimension:
            return profile, order

    raise AssertionError(
        "Interaction reconstruction bound was not reached"
    )


def analyze_one(T, labels, check_defects=True):
    n = len(T)
    m = max(labels) + 1

    stable, depth = stable_partition(labels, T)
    d_star = len(set(stable))

    d_k, _ = koopman_closure(labels, T)
    gap = d_star - d_k

    if gap < 0:
        raise AssertionError("Koopman space exceeded stable space")

    profile, r_min = interaction_profile(
        labels, T, stable, depth
    )

    if profile[-1] != d_star:
        raise AssertionError("Interaction algebra did not close")

    if depth > n - m:
        raise AssertionError("Refinement depth bound failed")

    if r_min > depth + 1:
        raise AssertionError("Interaction-order bound failed")

    defect_checks = 0
    if check_defects:
        for k in range(n + 1):
            rank = exact_rank(defect_matrix(labels, T, k))
            components = graph_component_count(labels, T, k)
            predicted = m - components

            if rank != predicted:
                raise AssertionError(
                    "DEFECT RANK FAILURE: "
                    f"T={T}, labels={labels}, k={k}, "
                    f"rank={rank}, predicted={predicted}, "
                    f"components={components}"
                )
            defect_checks += 1

    return {
        "n": n,
        "m": m,
        "stable_dimension": d_star,
        "koopman_dimension": d_k,
        "closure_gap": gap,
        "refinement_depth": depth,
        "interaction_profile": profile,
        "minimum_interaction_order": r_min,
        "defect_checks": defect_checks,
    }


def run_regressions():
    # Positive-gap four-state system.
    T1 = (0, 0, 1, 1)
    L1 = (0, 1, 0, 1)
    R1 = analyze_one(T1, L1)

    assert R1["stable_dimension"] == 4
    assert R1["koopman_dimension"] == 3
    assert R1["closure_gap"] == 1
    assert R1["minimum_interaction_order"] == 2

    # Zero-gap three-state system.
    T2 = (0, 2, 1)
    L2 = (0, 0, 1)
    R2 = analyze_one(T2, L2)

    assert R2["stable_dimension"] == 3
    assert R2["koopman_dimension"] == 3
    assert R2["closure_gap"] == 0

    # Identity map: no refinement and no defect.
    T3 = (0, 1, 2)
    L3 = (0, 1, 0)
    R3 = analyze_one(T3, L3)

    assert R3["refinement_depth"] == 0

    return {
        "positive_gap_example": R1,
        "zero_gap_example": R2,
        "identity_map_example": R3,
    }


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=4)
    parser.add_argument(
        "--skip-defect-checks",
        action="store_true",
        help="Skip exact defect-matrix versus graph-rank comparisons"
    )
    args = parser.parse_args()

    if not 1 <= args.max_n <= 5:
        parser.error("--max-n must be between 1 and 5")

    print("AQARION_AQ_FDDS_003")
    print("python:", sys.version.replace("\n", " "))
    print("platform:", platform.platform())
    print("max_n:", args.max_n)

    regressions = run_regressions()
    print("REGRESSION_TESTS: PASS")

    summary = []
    total_systems = 0
    total_defect_checks = 0

    csv_path = OUT / "aq_fdds003_results.csv"

    fields = [
        "n", "maps", "partitions", "systems",
        "positive_gap_systems", "max_gap",
        "max_refinement_depth", "max_interaction_order",
        "defect_checks"
    ]

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()

        for n in range(1, args.max_n + 1):
            maps = 0
            partition_count = 0
            systems = 0
            positive = 0
            max_gap = 0
            max_depth = 0
            max_order = 0
            defect_checks = 0

            all_partitions = list(partitions(n))
            partition_count = len(all_partitions)

            for T in itertools.product(range(n), repeat=n):
                maps += 1
                validate_map(T)

                for labels in all_partitions:
                    validate_partition(labels)

                    result = analyze_one(
                        T,
                        labels,
                        check_defects=not args.skip_defect_checks
                    )

                    systems += 1
                    total_systems += 1
                    defect_checks += result["defect_checks"]
                    total_defect_checks += result["defect_checks"]

                    positive += int(result["closure_gap"] > 0)
                    max_gap = max(max_gap, result["closure_gap"])
                    max_depth = max(
                        max_depth, result["refinement_depth"]
                    )
                    max_order = max(
                        max_order,
                        result["minimum_interaction_order"]
                    )

            row = {
                "n": n,
                "maps": maps,
                "partitions": partition_count,
                "systems": systems,
                "positive_gap_systems": positive,
                "max_gap": max_gap,
                "max_refinement_depth": max_depth,
                "max_interaction_order": max_order,
                "defect_checks": defect_checks,
            }
            writer.writerow(row)
            summary.append(row)

            print("N_SUMMARY:", json.dumps(row, sort_keys=True))

    report = {
        "experiment": "AQARION_AQ_FDDS_003",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "max_n": args.max_n,
        "total_systems": total_systems,
        "total_defect_checks": total_defect_checks,
        "regressions": regressions,
        "summary": summary,
        "status": "PASS",
        "arithmetic": "exact rational",
    }

    report_path = OUT / "aq_fdds003_report.json"
    report_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )

    manifest_path = OUT / "SHA256SUMS.txt"
    with open(manifest_path, "w") as f:
        for path in sorted([Path(__file__), csv_path, report_path]):
            f.write(f"{sha256(path)}  {path.as_posix()}\n")

    print("TOTAL_SYSTEMS:", total_systems)
    print("TOTAL_DEFECT_CHECKS:", total_defect_checks)
    print("STATUS: PASS")
    print("CSV:", csv_path)
    print("REPORT:", report_path)
    print("SHA256:", manifest_path)


if __name__ == "__main__":
    main()
