from pathlib import Path
from fractions import Fraction
from collections import defaultdict
from math import gcd, lcm
import hashlib
import json
import platform
import sys
import time

GOV = "FROZEN / EXACT / NO PROMOTION"

def check(condition, message):
    if not condition:
        raise RuntimeError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def axpy(target, other, factor):
    for key, value in other.items():
        new = target.get(key, 0) + factor * value
        if new:
            target[key] = new
        else:
            target.pop(key, None)

def decode(terms, width):
    result = {}
    for monomial, coefficient in terms:
        monomial = tuple(monomial)
        check(
            len(monomial) == width
            and all(type(e) is int and e >= 0 for e in monomial),
            "Invalid monomial"
        )
        check(type(coefficient) is int, "Noninteger coefficient")
        value = result.get(monomial, 0) + coefficient
        if value:
            result[monomial] = value
        else:
            result.pop(monomial, None)
    return result

def normalize_integer(vector):
    denominator = 1
    for value in vector.values():
        denominator = lcm(denominator, value.denominator)
    integer = {
        key: int(value * denominator)
        for key, value in vector.items()
        if value
    }
    divisor = 0
    for value in integer.values():
        divisor = gcd(divisor, abs(value))
    check(divisor > 0, "Zero kernel vector")
    integer = {key: value // divisor for key, value in integer.items()}
    if integer[min(integer)] < 0:
        integer = {key: -value for key, value in integer.items()}
    return integer

def main():
    start = time.time()
    output = Path(__file__).resolve().parent
    root = Path.home() / "AQARION_P2_D2_INLINE_ank8ggn6"

    source = root / "p2_d2_inline.py"
    matrix = root / "D2_n3.json"
    manifest_path = root / "MANIFEST_SHA256.json"

    expected_source = (
        "8aa1b78569bb061b9d06c911a80c3498"
        "35537e74cb731f75f485f923cfc18bee"
    )

    for path in (source, matrix, manifest_path):
        check(
            path.is_file() and not path.is_symlink(),
            "Missing or symlinked input: " + path.name
        )

    manifest = json.loads(manifest_path.read_text())
    source_hash = sha(source)
    matrix_hash = sha(matrix)

    check(
        source_hash == expected_source == manifest["p2_d2_inline.py"],
        "Unexpected preserved d2 source"
    )
    check(
        matrix_hash == manifest["D2_n3.json"],
        "Input matrix hash mismatch"
    )

    record = json.loads(matrix.read_text())
    variables = record["variables"]
    check(record["n"] == 3, "Expected n=3")
    check(record["indexing"] == "ZERO BASED", "Unexpected indexing")
    check(
        variables == ["A", "C", "E0", "E1", "E2", "B0", "B1", "B2"],
        "Unexpected variable order"
    )

    width = len(variables)
    columns = record["columns"]
    row_count = len(record["generators"])
    check(row_count == 9 and len(columns) == 16, "Unexpected dimensions")

    decoded = []
    for column in columns:
        check(column["degree"] == 3, "Expected degree-three column")
        entries = {}
        for entry in column["entries"]:
            row = entry["row"]
            check(
                type(row) is int and 0 <= row < row_count,
                "Invalid row index"
            )
            check(row not in entries, "Duplicate row entry")
            poly = decode(entry["terms"], width)
            check(
                all(sum(mon) == 1 for mon in poly),
                "Expected linear d2 entries"
            )
            entries[row] = poly
        decoded.append(entries)

    units = [
        tuple(1 if i == j else 0 for i in range(width))
        for j in range(width)
    ]

    unknowns = []
    images = []

    for column_index, entries in enumerate(decoded):
        for variable_index, unit in enumerate(units):
            unknowns.append((column_index, variable_index))
            image = {}
            for row, polynomial in entries.items():
                for monomial, coefficient in polynomial.items():
                    product = tuple(
                        a + b for a, b in zip(monomial, unit)
                    )
                    key = (row, product)
                    image[key] = image.get(key, 0) + coefficient
            images.append({key: value for key, value in image.items() if value})

    print(
        "n=3: solving degree-four kernel; "
        f"{len(unknowns)} coefficient unknowns",
        flush=True
    )

    pivots = {}
    relations = []

    for index, image in enumerate(images):
        residual = {key: Fraction(value) for key, value in image.items()}
        combination = {index: Fraction(1)}

        while residual:
            pivot = min(residual)
            if pivot not in pivots:
                scale = residual[pivot]
                residual = {
                    key: value / scale for key, value in residual.items()
                }
                combination = {
                    key: value / scale
                    for key, value in combination.items()
                }
                pivots[pivot] = (residual, combination)
                break

            base, base_combination = pivots[pivot]
            factor = residual[pivot]
            axpy(residual, base, -factor)
            axpy(combination, base_combination, -factor)
        else:
            relations.append(normalize_integer(combination))

    check(
        len(pivots) + len(relations) == len(unknowns),
        "Rank-nullity failure"
    )

    exported = []
    verified = 0

    for relation_index, relation in enumerate(relations):
        composition = defaultdict(int)
        entries = defaultdict(dict)

        for unknown_index, coefficient in relation.items():
            column_index, variable_index = unknowns[unknown_index]
            unit = units[variable_index]
            entries[column_index][unit] = coefficient

            for row, polynomial in decoded[column_index].items():
                for monomial, value in polynomial.items():
                    product = tuple(a + b for a, b in zip(monomial, unit))
                    composition[row, product] += coefficient * value

        check(
            all(value == 0 for value in composition.values()),
            "Integer composition failed"
        )

        exported.append({
            "label": ["degree4_QQ_basis", relation_index],
            "degree": 4,
            "entries": [
                {
                    "row": row,
                    "terms": [
                        [list(mon), coefficient]
                        for mon, coefficient in sorted(poly.items())
                    ]
                }
                for row, poly in sorted(entries.items())
            ]
        })
        verified += 1

    predicted = 9
    matched = len(relations) == predicted

    result = {
        "n": 3,
        "indexing": "ZERO BASED",
        "variables": variables,
        "row_labels": [column["label"] for column in columns],
        "row_degrees": [column["degree"] for column in columns],
        "columns": exported,
        "coefficient_basis_scope": (
            "Integer-normalized basis over QQ of the degree-four kernel; "
            "not asserted to be a Z-basis or a full module generating set"
        )
    }
    (output / "D3_n3_degree4_QQ.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )

    summary = {
        "status": "PASS" if matched else "COUNT_MISMATCH",
        "governance": GOV,
        "n": 3,
        "input_d2_source_sha256": source_hash,
        "input_d2_matrix_sha256": matrix_hash,
        "input_d2_manifest_sha256": sha(manifest_path),
        "source_sha256": sha(Path(__file__)),
        "unknowns": len(unknowns),
        "rank_over_QQ": len(pivots),
        "degree_four_kernel_dimension_over_QQ": len(relations),
        "predicted_dimension": predicted,
        "predicted_dimension_matches": matched,
        "integer_compositions_checked": verified,
        "all_integer_compositions_zero": True,
        "full_polynomial_kernel_generation": "NOT CHECKED",
        "integral_kernel_generation": "NOT CHECKED",
        "all_characteristics_generation": "NOT CHECKED",
        "python": platform.python_version(),
        "elapsed_seconds": round(time.time() - start, 3)
    }
    (output / "SUMMARY.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )

    hashes = {
        path.name: sha(path)
        for path in sorted(output.iterdir())
        if path.is_file() and path.name != "MANIFEST_SHA256.json"
    }
    (output / "MANIFEST_SHA256.json").write_text(
        json.dumps(hashes, indent=2) + "\n"
    )

    print("QQ matrix rank:", len(pivots))
    print("Degree-four kernel dimension:", len(relations))
    print("Predicted dimension:", predicted)
    print("Prediction matches:", matched)
    print("Exact integer compositions verified:", verified)
    print("Full kernel generation: NOT CHECKED")
    print("Integral generation: NOT CHECKED")
    print("SOURCE_SHA256=" + summary["source_sha256"])
    print("NEW_RESEARCH_DIRECTORY=" + str(output))
    print("Original d2 package was read only.")
    print(GOV)

    return 0 if matched else 1

if __name__ == "__main__":
    raise SystemExit(main())
