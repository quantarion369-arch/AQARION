#!/usr/bin/env python3
from collections import defaultdict
from math import comb
import argparse

FIELDS = (2, 3, 32003)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def forbidden_masks(n):
    all_e = (1 << n) - 1
    return (
        [all_e ^ (1 << i) for i in range(n)]
        + [(1 << i) | (1 << (n + i)) for i in range(n)]
        + [(1 << (n + i)) | (1 << (n + j))
           for i in range(n) for j in range(i + 1, n)]
    )


def induced_faces(support, nonfaces):
    faces = []
    face = support
    while True:
        if not any((face & g) == g for g in nonfaces):
            faces.append(face)
        if face == 0:
            break
        face = (face - 1) & support
    return faces


def make_chain_groups(faces):
    groups = defaultdict(list)
    for face in faces:
        groups[face.bit_count() - 1].append(face)
    require(-1 in groups, "Empty simplex missing")
    return dict(groups)


def boundary_columns(groups):
    maps = {}
    for dim, faces in groups.items():
        if dim < 0:
            continue
        lower = {
            face: i for i, face in enumerate(groups.get(dim - 1, []))
        }
        columns = []
        for face in faces:
            vertices = [
                v for v in range(face.bit_length())
                if (face >> v) & 1
            ]
            column = {}
            for pos, vertex in enumerate(vertices):
                subface = face ^ (1 << vertex)
                require(subface in lower, "Boundary face absent")
                column[lower[subface]] = 1 if pos % 2 == 0 else -1
            columns.append(column)
        maps[dim] = columns
    return maps


def verify_boundary_squared(groups, maps):
    top = max(groups, default=-1)
    for dim in range(1, top + 1):
        lower_map = maps.get(dim - 1, [])
        for column in maps.get(dim, []):
            total = {}
            for row, coefficient in column.items():
                for target, lower_coefficient in lower_map[row].items():
                    total[target] = (
                        total.get(target, 0)
                        + coefficient * lower_coefficient
                    )
            require(
                not any(total.values()),
                f"Boundary squared nonzero in dimension {dim}"
            )


def rank_mod_p(columns, prime):
    pivots = {}
    for column in columns:
        vector = {
            i: c % prime for i, c in column.items() if c % prime
        }
        while vector:
            pivot = max(vector)
            if pivot not in pivots:
                inverse = pow(vector[pivot], -1, prime)
                pivots[pivot] = {
                    i: c * inverse % prime for i, c in vector.items()
                }
                break
            factor = vector[pivot]
            for i, value in pivots[pivot].items():
                new_value = (
                    vector.get(i, 0) - factor * value
                ) % prime
                if new_value:
                    vector[i] = new_value
                else:
                    vector.pop(i, None)
    return len(pivots)


def homology_over_field(groups, maps, prime):
    ranks = {
        dim: rank_mod_p(columns, prime)
        for dim, columns in maps.items()
    }
    result = {}
    for dim, faces in groups.items():
        value = (
            len(faces)
            - ranks.get(dim, 0)
            - ranks.get(dim + 1, 0)
        )
        require(value >= 0, "Negative homology dimension")
        if value:
            result[dim] = value
    return result


def predicted_homology(n, U, V):
    a, b, c = len(U), len(V), len(U & V)

    if a == 0:
        if b == 0:
            return {-1: 1}
        if b == 1:
            return {}
        return {0: b - 1}

    if a == 1:
        return {0: 1} if c == 1 else {}

    if 2 <= a <= n - 2:
        return {}

    if a == n - 1:
        return {n - 3: 1} if b == c else {}

    if a == n:
        if b < n:
            rank = n - 1 - b
            return {n - 3: rank} if rank else {}
        return {n - 2: 1}

    raise AssertionError((n, a, b, c))


def add(table, i, j, value):
    if value:
        table[(i, j)] += value


def betti_from_classification(n):
    d = n - 2
    table = defaultdict(int)

    add(table, 0, 0, 1)
    add(table, n + 1, n * (n - 1), 1)

    for b in range(2, n + 1):
        add(table, b - 1, b * d,
            (b - 1) * comb(n, b))

    for b in range(1, n + 1):
        add(table, b, 1 + b * d,
            n * comb(n - 1, b - 1))

    for b in range(n):
        add(table, b + 1, n - 1 + b * d,
            n * comb(n - 1, b))

    for b in range(n):
        add(table, b + 2, n + b * d,
            (n - 1 - b) * comb(n, b))

    return dict(table)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=5)
    args = parser.parse_args()
    require(3 <= args.max_n <= 7, "--max-n must be from 3 through 7")

    total = 0
    class_fail = 0
    field_fail = 0

    for n in range(3, args.max_n + 1):
        nonfaces = forbidden_masks(n)
        aggregate = {p: defaultdict(int) for p in FIELDS}
        count = 0

        for support in range(1 << (2 * n)):
            U = {i for i in range(n) if support & (1 << i)}
            V = {
                i for i in range(n)
                if support & (1 << (n + i))
            }

            expected = predicted_homology(n, U, V)
            faces = induced_faces(support, nonfaces)
            groups = make_chain_groups(faces)
            maps = boundary_columns(groups)
            verify_boundary_squared(groups, maps)

            actuals = {}
            for p in FIELDS:
                actual = homology_over_field(groups, maps, p)
                actuals[p] = actual

                if actual != expected:
                    class_fail += 1
                    if class_fail <= 10:
                        print(
                            "CLASSIFICATION FAIL",
                            "n=", n,
                            "U=", sorted(U),
                            "V=", sorted(V),
                            "field=", p,
                            "expected=", expected,
                            "actual=", actual
                        )

                size = support.bit_count()
                degree = len(U) + (n - 2) * len(V)
                for q, rank in actual.items():
                    stage = size - q - 1
                    aggregate[p][(stage, degree)] += rank

            if actuals[2] != actuals[3] or actuals[2] != actuals[32003]:
                field_fail += 1
                if field_fail <= 10:
                    print("FIELD DISAGREEMENT", n, support, actuals)

            count += 1

        target = betti_from_classification(n)
        for p in FIELDS:
            if dict(aggregate[p]) != target:
                print("BETTI FAIL", "n=", n, "field=", p)
                print("Computed:", dict(aggregate[p]))
                print("Expected:", target)
                raise SystemExit(1)

        total += count
        print(
            f"n={n}: supports={count}; "
            "classification checked; "
            "integer boundary^2 checked; "
            "three-field Betti checked"
        )

    print("=" * 60)
    print("TOTAL SUPPORTS:", total)
    print("CLASSIFICATION MISMATCHES:", class_fail)
    print("FIELD MISMATCHES:", field_fail)

    if class_fail or field_fail:
        raise SystemExit(1)

    print("FINAL: PASS / FINITE RANGE ONLY")


if __name__ == "__main__":
    main()
