#!/usr/bin/env python3
"""AQ-FDDS-006: exact Koopman characteristic-polynomial audit."""

import argparse
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
from pathlib import Path

OUT = Path("results")
OUT.mkdir(exist_ok=True)


def cycle_lengths(T):
    n = len(T)
    globally_seen = set()
    cycles = []

    for start in range(n):
        if start in globally_seen:
            continue

        path = []
        position = {}
        x = start

        while x not in globally_seen and x not in position:
            position[x] = len(path)
            path.append(x)
            x = T[x]

        if x in position:
            cycles.append(len(path) - position[x])

        globally_seen.update(path)

    return sorted(cycles)


def trace_powers(T):
    n = len(T)
    current = list(range(n))
    traces = []

    for _ in range(n):
        current = [T[x] for x in current]
        traces.append(sum(current[x] == x for x in range(n)))

    return traces


def characteristic_from_traces(traces):
    """Return coefficients in descending order, exact over Q."""
    n = len(traces)
    c = [Fraction(1)]

    for k in range(1, n + 1):
        value = sum(
            c[k - i] * traces[i - 1]
            for i in range(1, k + 1)
        )
        c.append(-value / k)

    if any(v.denominator != 1 for v in c):
        raise AssertionError("Nonintegral characteristic coefficient")

    return [int(v) for v in c]


def multiply_ascending(a, b):
    result = [0] * (len(a) + len(b) - 1)

    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y

    return result


def predicted_characteristic(n, cycles):
    q = n - sum(cycles)
    p = [1]

    for length in cycles:
        factor = [-1] + [0] * (length - 1) + [1]
        p = multiply_ascending(p, factor)

    p = [0] * q + p
    return list(reversed(p))


def analyze(T):
    n = len(T)
    cycles = cycle_lengths(T)
    q = n - sum(cycles)

    traces = trace_powers(T)
    actual = characteristic_from_traces(traces)
    predicted = predicted_characteristic(n, cycles)

    if actual != predicted:
        raise AssertionError(
            f"Characteristic mismatch: T={T}, "
            f"cycles={cycles}, actual={actual}, "
            f"predicted={predicted}"
        )

    return {
        "T": list(T),
        "transient_states": q,
        "cycle_lengths": cycles,
        "traces": traces,
        "characteristic_coefficients_descending": actual,
    }


def audit(n):
    count = 0
    cycle_types = Counter()
    max_transient = 0

    for T in product(range(n), repeat=n):
        result = analyze(T)
        count += 1
        cycle_types[tuple(result["cycle_lengths"])] += 1
        max_transient = max(
            max_transient, result["transient_states"]
        )

    return {
        "n": n,
        "maps": count,
        "cycle_type_count": len(cycle_types),
        "max_transient_states": max_transient,
        "cycle_type_histogram": [
            {
                "cycles": list(key),
                "maps": value,
            }
            for key, value in sorted(cycle_types.items())
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=5)
    args = parser.parse_args()

    if not 1 <= args.max_n <= 6:
        raise SystemExit("Use --max-n from 1 through 6.")

    print("AQARION_AQ_FDDS_006")
    print("python:", sys.version)
    print("platform:", platform.platform())
    print("max_n:", args.max_n)
    print("arithmetic: exact integer and rational")

    summaries = []

    for n in range(1, args.max_n + 1):
        result = audit(n)
        summaries.append(result)

        print(
            "N_SUMMARY:",
            json.dumps(
                {
                    k: v for k, v in result.items()
                    if k != "cycle_type_histogram"
                },
                sort_keys=True,
            ),
        )

    report = {
        "experiment": "AQARION_AQ_FDDS_006",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "max_n": args.max_n,
        "arithmetic": "exact integer and rational",
        "summaries": summaries,
    }

    path = OUT / "aq_fdds006_report.json"
    path.write_text(json.dumps(report, indent=2) + "\n")

    print("REPORT:", path)
    print("STATUS: PASS")


if __name__ == "__main__":
    main()
