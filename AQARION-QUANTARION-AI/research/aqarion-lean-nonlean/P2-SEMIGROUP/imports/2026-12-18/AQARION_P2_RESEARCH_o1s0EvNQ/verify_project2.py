#!/usr/bin/env python3
import csv
import hashlib
import json
import platform
import time
from itertools import combinations
from math import comb
from pathlib import Path

MATRIX_MAX = 12
SUPPORT_MAX = 5
MATRIX_FIELDS = (2, 3, 5, 101, 32003)
HOMOLOGY_FIELDS = (2, 32003)

ROOT = Path(__file__).resolve().parent
START = time.time()

def check(condition, message):
    if not condition:
        raise RuntimeError(message)

def subsets(n):
    for k in range(n + 1):
        yield from combinations(range(n), k)

def add(dst, src, scale=1):
    for face, coefficient in src.items():
        dst[face] = dst.get(face, 0) + scale * coefficient
        if dst[face] == 0:
            del dst[face]

def boundary(chain):
    result = {}
    for face, coefficient in chain.items():
        for j in range(len(face)):
            part = face[:j] + face[j + 1:]
            add(result, {part: coefficient * (-1) ** j})
    return result

def cone(n, i, chain):
    return {
        face + (n + i,): coefficient * (-1) ** len(face)
        for face, coefficient in chain.items()
    }

def determinant(matrix):
    a = [row[:] for row in matrix]
    n = len(a)
    if n == 0:
        return 1
    sign = 1
    previous = 1
    for k in range(n - 1):
        pivot = next(
            (i for i in range(k, n) if a[i][k] != 0),
            None
        )
        if pivot is None:
            return 0
        if pivot != k:
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        value = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = a[i][j] * value - a[i][k] * a[k][j]
                check(
                    numerator % previous == 0,
                    "Nonexact Bareiss division"
                )
                a[i][j] = numerator // previous
            a[i][k] = 0
        previous = value
    return sign * a[-1][-1]

def rank_mod(matrix, prime):
    if not matrix:
        return 0
    a = [[x % prime for x in row] for row in matrix]
    rows = len(a)
    columns = len(a[0])
    pivot_row = 0

    for column in range(columns):
        pivot = next(
            (
                i for i in range(pivot_row, rows)
                if a[i][column] != 0
            ),
            None
        )
        if pivot is None:
            continue

        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        inverse = pow(a[pivot_row][column], -1, prime)
        a[pivot_row] = [
            x * inverse % prime for x in a[pivot_row]
        ]

        for i in range(pivot_row + 1, rows):
            coefficient = a[i][column]
            if coefficient:
                for j in range(column, columns):
                    a[i][j] = (
                        a[i][j] - coefficient * a[pivot_row][j]
                    ) % prime

        pivot_row += 1
        if pivot_row == rows:
            break

    return pivot_row

def encode_chain(chain):
    return [
        {"simplex": list(face), "coefficient": coefficient}
        for face, coefficient in sorted(chain.items())
    ]

def check_chains(n):
    targets = []
    lifts = []

    for i in range(n):
        facet = tuple(j for j in range(n) if j != i)
        target = {
            face: (-1) ** i * coefficient
            for face, coefficient in boundary({facet: 1}).items()
        }

        check(not boundary(target), f"Target is not a cycle: n={n}, i={i}")

        lift = cone(n, i, target)
        check(
            boundary(lift) == target,
            f"Cone boundary mismatch: n={n}, i={i}"
        )

        targets.append(target)
        lifts.append(lift)

    total = {}
    for target in targets:
        add(total, target)
    check(not total, f"SUM(t_i) is nonzero: n={n}")

    selected_faces = [
        tuple(j for j in range(n) if j not in (i, n - 1))
        for i in range(n - 1)
    ]

    selected_matrix = [
        [targets[j].get(face, 0) for j in range(n - 1)]
        for face in selected_faces
    ]

    selected_determinant = determinant(selected_matrix)
    check(
        abs(selected_determinant) == 1,
        f"Target independence minor is not a unit: n={n}"
    )

    gamma = {}
    for lift in lifts:
        add(gamma, lift)
    check(not boundary(gamma), f"Top cycle boundary is nonzero: n={n}")

    return {
        "n": n,
        "indexing": "ZERO BASED: E_i=i; B_i=n+i",
        "target_basis_indices": list(range(n - 1)),
        "target_cycles": [encode_chain(t) for t in targets],
        "relative_lifts": [encode_chain(z) for z in lifts],
        "top_cycle": encode_chain(gamma),
        "target_independence_rows": [
            list(face) for face in selected_faces
        ],
        "target_independence_determinant": selected_determinant,
        "scope": (
            "Chain identities and independence minor checked. "
            "Integral generation uses the written simplex-exactness proof."
        ),
    }

def connecting_matrix(n, attachment):
    return [
        [
            int(row == column) if column < n - 1 else -1
            for column in attachment
        ]
        for row in range(n - 1)
    ]

def selected_minor_indices(n, attachment):
    b = len(attachment)

    if b == n:
        return list(range(n - 1)), list(range(n - 1))

    if n - 1 not in attachment:
        return list(attachment), list(range(b))

    ordinary = [i for i in attachment if i != n - 1]
    extra = next(i for i in range(n - 1) if i not in ordinary)

    return ordinary + [extra], list(range(b))

def induced_faces(n, E_support, B_support):
    faces = []

    for size in range(1, min(len(E_support), n - 2) + 1):
        faces.extend(combinations(E_support, size))

    for i in B_support:
        available = tuple(j for j in E_support if j != i)

        for size in range(min(len(available), n - 2) + 1):
            for face in combinations(available, size):
                faces.append(face + (n + i,))

    return faces

def reduced_homology(n, E_support, B_support, prime):
    faces = induced_faces(n, E_support, B_support)

    if not faces:
        return {-1: 1}

    top = max(map(len, faces)) - 1

    groups = {
        q: sorted(face for face in faces if len(face) == q + 1)
        for q in range(top + 1)
    }

    dimensions = {q: len(group) for q, group in groups.items()}
    ranks = {0: 1}

    for q in range(1, top + 1):
        lower_index = {
            face: i for i, face in enumerate(groups[q - 1])
        }
        matrix = [
            [0] * dimensions[q]
            for _ in groups[q - 1]
        ]

        for column, face in enumerate(groups[q]):
            for j in range(len(face)):
                part = face[:j] + face[j + 1:]
                check(
                    part in lower_index,
                    "Constructed face set is not downward closed"
                )
                matrix[lower_index[part]][column] = (-1) ** j

        ranks[q] = rank_mod(matrix, prime)

    result = {}

    for q in groups:
        value = dimensions[q] - ranks[q] - ranks.get(q + 1, 0)
        check(value >= 0, "Negative computed homology dimension")
        if value:
            result[q] = value

    return result

def predicted_homology(n, E_support, B_support):
    a = len(E_support)
    b = len(B_support)

    if a == 0:
        if b == 0:
            return {-1: 1}
        return {0: b - 1} if b >= 2 else {}

    if a == 1:
        return {0: 1} if E_support[0] in B_support else {}

    if a == n - 1:
        return (
            {n - 3: 1}
            if set(B_support) <= set(E_support)
            else {}
        )

    if a == n:
        if b <= n - 2:
            return {n - 3: n - 1 - b}
        return {n - 2: 1} if b == n else {}

    return {}

def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0

def predicted_betti(n):
    d = n - 2
    result = {
        (0, 0): 1,
        (n + 1, n * (n - 1)): 1,
    }

    for k in range(1, n + 1):
        terms = (
            ((k - 1) * d + 2, (n - k + 1) * choose(n, k - 2)),
            (k * d + 1, 2 * (n - k + 1) * choose(n, k - 1)),
            ((k + 1) * d, k * choose(n, k + 1)),
        )

        for degree, coefficient in terms:
            if coefficient:
                key = (k, degree)
                result[key] = result.get(key, 0) + coefficient

    return result

def polynomial(terms):
    parts = []
    for degree, coefficient in sorted(terms):
        if degree == 0:
            term = str(coefficient)
        else:
            power = "t" if degree == 1 else f"t^{degree}"
            term = power if coefficient == 1 else f"{coefficient}*{power}"
        parts.append(term)
    return " + ".join(parts) if parts else "0"

def write_json(name, data):
    (ROOT / name).write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n"
    )

def main():
    print("AQARION PROJECT 2 — TERMUX AUDIT", flush=True)
    print("=" * 64, flush=True)

    chain_records = []
    matrix_cases = 0
    matrix_field_tests = 0

    with (ROOT / "CONNECTING_CERTIFICATES.jsonl").open("w") as output:
        for n in range(3, MATRIX_MAX + 1):
            chain_records.append(check_chains(n))
            count = 0

            for attachment in subsets(n):
                matrix = connecting_matrix(n, attachment)
                expected_rank = min(len(attachment), n - 1)

                rows, columns = selected_minor_indices(n, attachment)
                minor = [
                    [matrix[i][j] for j in columns]
                    for i in rows
                ]

                check(
                    len(rows) == len(columns) == expected_rank,
                    "Incorrect selected minor size"
                )

                value = determinant(minor)
                check(
                    abs(value) == 1,
                    f"Connecting minor is not a unit: n={n}, U={attachment}"
                )

                for prime in MATRIX_FIELDS:
                    actual_rank = rank_mod(matrix, prime)
                    check(
                        actual_rank == expected_rank,
                        (
                            f"Rank mismatch: n={n}, U={attachment}, "
                            f"p={prime}, actual={actual_rank}, "
                            f"expected={expected_rank}"
                        )
                    )
                    matrix_field_tests += 1

                output.write(json.dumps({
                    "n": n,
                    "U_zero_based": attachment,
                    "matrix": matrix,
                    "rank": expected_rank,
                    "minor_rows": rows,
                    "minor_columns": columns,
                    "minor_determinant": value,
                    "upper_bound": "min(number_of_rows, number_of_columns)",
                }) + "\n")

                count += 1
                matrix_cases += 1

            print(
                f"n={n:2d} | integral chains PASS | "
                f"matrix cases={count:5d} | integer unit minors PASS | "
                "five fields PASS",
                flush=True
            )

    write_json("CHAIN_CLASSES.json", chain_records)

    support_cases = 0
    homology_tests = 0
    betti_records = []

    with (ROOT / "SUPPORT_HOMOLOGY.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow([
            "n",
            "E_support_zero_based",
            "B_support_zero_based",
            "field",
            "reduced_homology",
        ])

        for n in range(3, SUPPORT_MAX + 1):
            empirical_betti = {prime: {} for prime in HOMOLOGY_FIELDS}
            count = 0

            for E_support in subsets(n):
                for B_support in subsets(n):
                    prediction = predicted_homology(
                        n, E_support, B_support
                    )

                    for prime in HOMOLOGY_FIELDS:
                        actual = reduced_homology(
                            n, E_support, B_support, prime
                        )

                        check(
                            actual == prediction,
                            (
                                f"Homology mismatch: n={n}, "
                                f"T={E_support}, U={B_support}, p={prime}, "
                                f"actual={actual}, predicted={prediction}"
                            )
                        )

                        writer.writerow([
                            n,
                            json.dumps(E_support),
                            json.dumps(B_support),
                            prime,
                            json.dumps(actual, sort_keys=True),
                        ])

                        for q, dimension in actual.items():
                            stage = (
                                len(E_support) + len(B_support) - q - 1
                            )
                            degree = (
                                len(E_support)
                                + len(B_support) * (n - 2)
                            )

                            key = (stage, degree)
                            table = empirical_betti[prime]
                            table[key] = table.get(key, 0) + dimension

                        homology_tests += 1

                    support_cases += 1
                    count += 1

            expected = predicted_betti(n)

            for prime in HOMOLOGY_FIELDS:
                check(
                    empirical_betti[prime] == expected,
                    f"Weighted Hochster mismatch: n={n}, p={prime}"
                )

            betti_records.append({
                "n": n,
                "fields_checked": HOMOLOGY_FIELDS,
                "weighted_betti": [
                    {"stage": k, "degree": j, "rank": value}
                    for (k, j), value in sorted(expected.items())
                ],
            })

            print(
                f"n={n:2d} | all induced supports={count:5d} | "
                "direct homology PASS | weighted Hochster PASS",
                flush=True
            )

            for stage in range(n + 2):
                terms = [
                    (degree, coefficient)
                    for (k, degree), coefficient in expected.items()
                    if k == stage
                ]
                print(
                    f"       beta_{stage}(t) = {polynomial(terms)}",
                    flush=True
                )

    write_json("WEIGHTED_BETTI.json", betti_records)

    summary = {
        "status": "PASS",
        "governance": "FROZEN / EXACT / NO PROMOTION",
        "matrix_n_range": [3, MATRIX_MAX],
        "matrix_subsets": matrix_cases,
        "matrix_fields": MATRIX_FIELDS,
        "matrix_field_rank_tests": matrix_field_tests,
        "integral_connecting_unit_minors": matrix_cases,
        "integral_sphere_cycles": sum(range(3, MATRIX_MAX + 1)),
        "target_independence_unit_minors": MATRIX_MAX - 2,
        "support_n_range": [3, SUPPORT_MAX],
        "induced_support_pairs": support_cases,
        "homology_fields": HOMOLOGY_FIELDS,
        "homology_field_tests": homology_tests,
        "weighted_Hochster_aggregation": "PASS",
        "source_sha256": hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "elapsed_seconds": round(time.time() - START, 3),
        "scope": [
            "Finite verification, not a uniform proof.",
            "Chain identities and selected determinants are exact integers.",
            "Direct homology is computed over two finite fields.",
            "Every independent E-support/B-support pair is enumerated in range.",
            "Matrix entries are constructed from the proved connecting formula.",
            "Matrix and homology checks share one modular rank routine.",
            "Integral target generation uses the written simplex-exactness proof.",
            "Original-ring regularity and syzygy generation are not checked.",
            "Integral exactness of a full resolution and Lean are not checked.",
            "No archived project receipts are read or modified.",
        ],
    }

    write_json("SUMMARY.json", summary)

    artifact_names = [
        "verify_project2.py",
        "CHAIN_CLASSES.json",
        "CONNECTING_CERTIFICATES.jsonl",
        "SUPPORT_HOMOLOGY.csv",
        "WEIGHTED_BETTI.json",
        "SUMMARY.json",
    ]

    manifest = {
        name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in artifact_names
    }
    write_json("MANIFEST_SHA256.json", manifest)

    print("=" * 64, flush=True)
    print("ALL FINITE CHECKS PASSED", flush=True)
    print(f"Integral sphere cycles:       {summary['integral_sphere_cycles']}")
    print(f"Target independence minors:   {summary['target_independence_unit_minors']}")
    print(f"Connecting matrix cases:      {matrix_cases}")
    print(f"Integer connecting minors:    {matrix_cases}")
    print(f"Finite-field matrix tests:    {matrix_field_tests}")
    print(f"Independent support pairs:    {support_cases}")
    print(f"Direct homology field tests:  {homology_tests}")
    print("Weighted Hochster sums:       PASS")
    print("SOURCE_SHA256=" + summary["source_sha256"])
    print("NEW_RESEARCH_DIRECTORY=" + str(ROOT))
    print("Uniform proof remains the written integral argument.")
    print("FROZEN / EXACT / NO PROMOTION", flush=True)

if __name__ == "__main__":
    main()
