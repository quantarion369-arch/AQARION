#!/usr/bin/env python3
"""
AQARION AQ-FDDS-005
Stable-refinement horizon versus full Koopman closure.

Exact arithmetic: fractions.Fraction.
Standard library plus AQ-FDDS-003 partition enumeration.
"""

import argparse
import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
from pathlib import Path

from aq_fdds003 import partitions, stable_partition

OUT = Path("results")
OUT.mkdir(exist_ok=True)


def canonicalize(values):
    lookup = {}
    result = []
    for value in values:
        if value not in lookup:
            lookup[value] = len(lookup)
        result.append(lookup[value])
    return tuple(result)


def exact_rank_columns(columns, n):
    """Independent Gaussian elimination over Q."""
    if not columns:
        return 0

    a = [
        [Fraction(columns[j][i]) for j in range(len(columns))]
        for i in range(n)
    ]

    rows = n
    cols = len(columns)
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
        p = a[rank][col]

        for c in range(col, cols):
            a[rank][c] /= p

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


def indicator(labels, j):
    return tuple(int(v == j) for v in labels)


def koopman(f, T):
    return tuple(f[T[x]] for x in range(len(T)))


def direct_itinerary_partition(labels, T, horizon):
    signatures = []

    for x in range(len(T)):
        state = x
        signature = []

        for _ in range(horizon + 1):
            signature.append(labels[state])
            state = T[state]

        signatures.append(tuple(signature))

    return canonicalize(signatures)


def initial_generators(labels):
    return [
        indicator(labels, j)
        for j in range(max(labels) + 1)
    ]


def horizon_generators(labels, T, horizon):
    frontier = initial_generators(labels)
    columns = []

    for _ in range(horizon + 1):
        columns.extend(frontier)
        frontier = [koopman(f, T) for f in frontier]

    return columns


def full_koopman_closure(labels, T):
    n = len(T)
    frontier = initial_generators(labels)
    columns = list(frontier)
    dimension = exact_rank_columns(columns, n)

    for _ in range(n + 1):
        next_frontier = [koopman(f, T) for f in frontier]
        next_dimension = exact_rank_columns(
            columns + next_frontier, n
        )

        if next_dimension == dimension:
            return dimension, columns

        columns.extend(next_frontier)
        frontier = next_frontier
        dimension = next_dimension

    raise AssertionError("Full Koopman closure failed to stabilize")


def vector_layers(labels, T, horizon):
    frontier = initial_generators(labels)
    layers = []

    for _ in range(horizon + 1):
        layers.append([list(v) for v in frontier])
        frontier = [koopman(f, T) for f in frontier]

    return layers


def analyze(T, labels):
    n = len(T)
    stable, depth = stable_partition(labels, T)

    direct = direct_itinerary_partition(labels, T, depth)

    if direct != stable:
        raise AssertionError(
            f"Direct itinerary mismatch: T={T}, labels={labels}, "
            f"depth={depth}, stable={stable}, direct={direct}"
        )

    early_columns = horizon_generators(labels, T, depth)
    d_star = exact_rank_columns(early_columns, n)

    d_infinity, full_columns = full_koopman_closure(labels, T)

    d_stable = max(stable) + 1

    if d_infinity > d_stable:
        raise AssertionError("Koopman closure exceeds stable space")

    return {
        "n": n,
        "m": max(labels) + 1,
        "T": list(T),
        "labels": list(labels),
        "stable_labels": list(stable),
        "refinement_depth": depth,
        "d_star": d_star,
        "d_infinity": d_infinity,
        "d_stable": d_stable,
        "late_growth": d_infinity - d_star,
        "total_closure_gap": d_stable - d_infinity,
        "early_rank": d_star,
        "full_rank": d_infinity,
        "early_generators": [list(v) for v in early_columns],
        "full_generators": [list(v) for v in full_columns],
        "layers": vector_layers(labels, T, max(depth, n)),
    }


def audit(n):
    systems = 0
    late_growth_systems = 0
    max_late_growth = 0
    max_total_gap = 0
    witness = None

    for T in product(range(n), repeat=n):
        for labels in partitions(n):
            result = analyze(T, labels)
            systems += 1

            late = result["late_growth"]
            total_gap = result["total_closure_gap"]

            if late > 0:
                late_growth_systems += 1

            if late > max_late_growth:
                max_late_growth = late
                witness = result

            max_total_gap = max(max_total_gap, total_gap)

    return {
        "n": n,
        "systems": systems,
        "late_growth_systems": late_growth_systems,
        "max_late_growth": max_late_growth,
        "max_total_closure_gap": max_total_gap,
        "witness": witness,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=4)
    args = parser.parse_args()

    if args.max_n < 1 or args.max_n > 5:
        raise SystemExit("Use --max-n from 1 through 5.")

    print("AQARION_AQ_FDDS_005")
    print("python:", sys.version)
    print("platform:", platform.platform())
    print("max_n:", args.max_n)
    print("arithmetic: exact rational")

    summaries = []
    global_witness = None

    for n in range(1, args.max_n + 1):
        result = audit(n)

        summary = {
            key: value
            for key, value in result.items()
            if key != "witness"
        }
        summaries.append(summary)

        print("N_SUMMARY:", json.dumps(summary, sort_keys=True))

        if result["witness"] is not None and global_witness is None:
            global_witness = result["witness"]

    report = {
        "experiment": "AQARION_AQ_FDDS_005",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "max_n": args.max_n,
        "arithmetic": "exact rational",
        "summaries": summaries,
        "first_late_growth_witness": global_witness,
    }

    report_path = OUT / "aq_fdds005_report.json"
    report_path.write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )

    csv_path = OUT / "aq_fdds005_results.csv"

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "n",
                "systems",
                "late_growth_systems",
                "max_late_growth",
                "max_total_closure_gap",
            ],
        )
        writer.writeheader()
        writer.writerows(summaries)

    print("REPORT:", report_path)
    print("CSV:", csv_path)
    print("STATUS: PASS")


if __name__ == "__main__":
    main()
