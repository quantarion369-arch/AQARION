from pathlib import Path
from collections import defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement
from math import prod
import hashlib
import json
import platform
import shutil
import tempfile
import time

GOV = "FROZEN / EXACT / NO PROMOTION"
WIDTH = 8
NROWS = 16

def check(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def compositions(total, width):
    for choices in combinations_with_replacement(range(width), total):
        result = [0] * width
        for j in choices:
            result[j] += 1
        yield tuple(result)

def add_monomials(a, b):
    return tuple(x + y for x, y in zip(a, b))

def axpy(target, other, factor):
    for key, value in other.items():
        value2 = target.get(key, Fraction(0)) + factor * value
        if value2:
            target[key] = value2
        else:
            target.pop(key, None)

def sparse_rank(vectors):
    pivots = {}
    independent = []
    pivot_rows = []
    pivot_values = []

    for index, vector in enumerate(vectors):
        residual = {
            key: Fraction(value)
            for key, value in vector.items()
            if value
        }

        while residual:
            pivot = min(residual)

            if pivot in pivots:
                factor = residual[pivot]
                axpy(residual, pivots[pivot], -factor)
            else:
                scale = residual[pivot]
                normalized = {
                    key: value / scale
                    for key, value in residual.items()
                }
                pivots[pivot] = normalized
                independent.append(index)
                pivot_rows.append(pivot)
                pivot_values.append(scale)
                break

    return {
        "rank": len(pivots),
        "independent": independent,
        "pivot_rows": pivot_rows,
        "pivot_values": pivot_values,
    }

def main():
    start = time.time()
    home = Path.home()
    d2root = home / "AQARION_P2_D2_INLINE_ank8ggn6"
    d3root = home / "AQARION_P2_D3_N3_hyatqR"

    expected_d2_source = (
        "8aa1b78569bb061b9d06c911a80c3498"
        "35537e74cb731f75f485f923cfc18bee"
    )
    expected_d3_source = (
        "401dc37c8738ada493b481aeb6f0c0f2d"
        "84c2957441280c1c5ab547d5be17d3e"
    )

    d2manifest = json.loads(
        (d2root / "MANIFEST_SHA256.json").read_text()
    )
    d3manifest = json.loads(
        (d3root / "MANIFEST_SHA256.json").read_text()
    )

    d2path = d2root / "D2_n3.json"
    d3path = d3root / "D3_n3_degree4_QQ.json"
    d2source = d2root / "p2_d2_inline.py"
    d3source = d3root / "p2_d3_n3.py"

    for path in (d2path, d3path, d2source, d3source):
        check(path.is_file() and not path.is_symlink(),
              "Missing or symlinked input: " + str(path))

    check(sha(d2source) == expected_d2_source
          == d2manifest["p2_d2_inline.py"],
          "D2 source linkage failure")
    check(sha(d2path) == d2manifest["D2_n3.json"],
          "D2 matrix hash failure")
    check(sha(d3source) == expected_d3_source
          == d3manifest["p2_d3_n3.py"],
          "D3 source linkage failure")
    check(sha(d3path) == d3manifest["D3_n3_degree4_QQ.json"],
          "D3 matrix hash failure")

    d2 = json.loads(d2path.read_text())
    d3 = json.loads(d3path.read_text())

    variables = ["A", "C", "E0", "E1", "E2", "B0", "B1", "B2"]
    check(d2["n"] == d3["n"] == 3, "Wrong n")
    check(d2["variables"] == d3["variables"] == variables,
          "Variable-order mismatch")
    check(len(d2["columns"]) == 16, "Expected 16 D2 columns")
    check(len(d3["columns"]) == 9, "Expected 9 D3 columns")
    check(d3["row_labels"] == [c["label"] for c in d2["columns"]],
          "D3 row basis mismatch")

    degree2 = list(compositions(2, WIDTH))
    degree3 = list(compositions(3, WIDTH))
    degree2_index = {m: i for i, m in enumerate(degree2)}
    degree3_index = {m: i for i, m in enumerate(degree3)}

    check(len(degree2) == 36 and len(degree3) == 120,
          "Monomial count failure")

    unit = []
    for j in range(WIDTH):
        m = [0] * WIDTH
        m[j] = 1
        unit.append(tuple(m))

    # Construct the 576 columns of the degree-five d2 map.
    # A coefficient-space coordinate is (D2 column, degree-two monomial).
    d2_columns = []
    for column in d2["columns"]:
        rows = {}
        check(column["degree"] == 3, "Unexpected D2 shift")
        for entry in column["entries"]:
            row = entry["row"]
            check(0 <= row < 9, "Invalid D2 row")
            terms = {}
            for mon, coefficient in entry["terms"]:
                mon = tuple(mon)
                check(len(mon) == WIDTH and sum(mon) == 1,
                      "D2 entry is not linear")
                check(type(coefficient) is int, "Noninteger D2 coefficient")
                terms[mon] = terms.get(mon, 0) + coefficient
            rows[row] = {m: c for m, c in terms.items() if c}
        d2_columns.append(rows)

    d2_degree5 = []
    for column_index, rows in enumerate(d2_columns):
        for multiplier in degree2:
            image = {}
            for row, terms in rows.items():
                for mon, coefficient in terms.items():
                    target = add_monomials(mon, multiplier)
                    key = row * len(degree3) + degree3_index[target]
                    image[key] = image.get(key, 0) + coefficient
            d2_degree5.append({k: v for k, v in image.items() if v})

    check(len(d2_degree5) == 16 * 36 == 576,
          "Wrong degree-five D2 domain dimension")

    print("Computing exact rational rank of degree-five d2: 576 columns",
          flush=True)
    d2rank = sparse_rank(d2_degree5)
    kernel_dimension = 576 - d2rank["rank"]

    # Construct the 72 degree-one multiples of the nine saved D3 columns.
    d3_multiples = []
    labels = []

    for j, column in enumerate(d3["columns"]):
        check(column["degree"] == 4, "Unexpected D3 shift")
        linear_entries = []

        for entry in column["entries"]:
            row = entry["row"]
            check(0 <= row < 16, "Invalid D3 row")
            for mon, coefficient in entry["terms"]:
                mon = tuple(mon)
                check(len(mon) == WIDTH and sum(mon) == 1,
                      "D3 entry is not linear")
                check(type(coefficient) is int,
                      "Noninteger D3 coefficient")
                linear_entries.append((row, mon, coefficient))

        for variable_index, multiplier in enumerate(unit):
            vector = {}
            for row, mon, coefficient in linear_entries:
                degree2_mon = add_monomials(mon, multiplier)
                key = row * len(degree2) + degree2_index[degree2_mon]
                vector[key] = vector.get(key, 0) + coefficient
            d3_multiples.append({k: v for k, v in vector.items() if v})
            labels.append((j, variables[variable_index]))

    check(len(d3_multiples) == 72, "Expected 72 D3 multiples")

    # Check d2*d3=0 for every degree-one multiple over Z.
    for j, vector in enumerate(d3_multiples):
        composition = defaultdict(int)
        for coordinate, coefficient in vector.items():
            column_index, mon_index = divmod(coordinate, len(degree2))
            multiplier = degree2[mon_index]
            for row, terms in d2_columns[column_index].items():
                for mon, value in terms.items():
                    target = add_monomials(mon, multiplier)
                    key = row * len(degree3) + degree3_index[target]
                    composition[key] += coefficient * value
        check(
            all(value == 0 for value in composition.values()),
            "Nonzero integer composition at D3 multiple " + str(j)
        )

    print("All 72 degree-five compositions: exact integer zero",
          flush=True)
    print("Computing exact rational rank of D3 multiples",
          flush=True)
    d3rank = sparse_rank(d3_multiples)

    image_rank = d3rank["rank"]
    q_equality = image_rank == kernel_dimension

    # A unit determinant minor proves the generated integer lattice
    # is saturated in the ambient coefficient lattice.
    determinant = Fraction(1)
    for value in d3rank["pivot_values"]:
        determinant *= value

    unit_minor = (
        image_rank > 0
        and determinant.denominator == 1
        and abs(determinant.numerator) == 1
    )

    output = Path(tempfile.mkdtemp(
        prefix="AQARION_P2_D3_N3_DEG5_",
        dir=home
    ))

    source_copy = output / Path(__file__).name
    shutil.copyfile(__file__, source_copy)

    certificate = {
        "n": 3,
        "degree": 5,
        "coefficient_space_dimension": 576,
        "d2_degree5_rank_over_QQ": d2rank["rank"],
        "d2_degree5_kernel_dimension_over_QQ": kernel_dimension,
        "d3_degree5_multiple_count": 72,
        "d3_degree5_multiple_rank_over_QQ": image_rank,
        "d2d3_all_zero_over_Z": True,
        "equality_of_images_and_kernels_over_QQ": q_equality,
        "unit_minor_determinant": (
            str(determinant.numerator)
            if determinant.denominator == 1
            else str(determinant)
        ),
        "unit_minor_certificate": unit_minor,
        "selected_d3_multiple_indices": d3rank["independent"],
        "selected_coefficient_coordinates": d3rank["pivot_rows"],
        "selected_multiple_labels": [
            [labels[i][0], labels[i][1]]
            for i in d3rank["independent"]
        ],
        "scope": (
            "Degree-five graded piece only. "
            "No claim about higher degrees or a complete resolution."
        )
    }

    (output / "D3_n3_degree5_certificate.json").write_text(
        json.dumps(certificate, indent=2) + "\n"
    )

    summary = {
        "status": (
            "INTEGRAL_DEGREE5_PASS"
            if q_equality and unit_minor
            else "RATIONAL_DEGREE5_PASS"
            if q_equality
            else "DIMENSION_MISMATCH"
        ),
        "governance": GOV,
        "d2_source_sha256": sha(d2source),
        "d2_matrix_sha256": sha(d2path),
        "d3_source_sha256": sha(d3source),
        "d3_matrix_sha256": sha(d3path),
        "degree5_d2_rank_QQ": d2rank["rank"],
        "degree5_kernel_dimension_QQ": kernel_dimension,
        "degree5_d3_image_rank_QQ": image_rank,
        "degree5_QQ_equality": q_equality,
        "unit_minor_determinant": str(determinant),
        "unit_minor_pass": unit_minor,
        "all_72_compositions_zero_over_Z": True,
        "higher_degree_generation": "NOT CHECKED",
        "complete_resolution": "NOT ESTABLISHED",
        "python": platform.python_version(),
        "elapsed_seconds": round(time.time() - start, 3)
    }

    (output / "SUMMARY.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )

    hashes = {
        p.name: sha(p)
        for p in sorted(output.iterdir())
        if p.is_file()
    }
    (output / "MANIFEST_SHA256.json").write_text(
        json.dumps(hashes, indent=2) + "\n"
    )

    print()
    print("DEGREE-FIVE D2 RANK OVER QQ:", d2rank["rank"])
    print("DEGREE-FIVE KERNEL DIMENSION OVER QQ:", kernel_dimension)
    print("D3 MULTIPLE COUNT:", len(d3_multiples))
    print("D3 MULTIPLE RANK OVER QQ:", image_rank)
    print("IMAGE = KERNEL OVER QQ:", q_equality)
    print("UNIT MINOR DETERMINANT:", determinant)
    print("INTEGRAL SATURATION CERTIFICATE:", unit_minor)
    print("ALL 72 COMPOSITIONS ZERO OVER Z: PASS")
    print("HIGHER-DEGREE GENERATION: NOT CHECKED")
    print("NEW_RESEARCH_DIRECTORY=" + str(output))
    print("SOURCE_SHA256=" + sha(source_copy))
    print(GOV)

    return 0 if q_equality else 2

if __name__ == "__main__":
    raise SystemExit(main())
