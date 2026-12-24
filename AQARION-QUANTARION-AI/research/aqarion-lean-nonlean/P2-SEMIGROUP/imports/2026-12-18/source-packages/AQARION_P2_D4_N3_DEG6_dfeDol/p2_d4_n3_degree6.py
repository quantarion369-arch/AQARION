from pathlib import Path
from fractions import Fraction
from itertools import combinations_with_replacement
from collections import defaultdict
from math import gcd, lcm
import hashlib
import json
import platform
import time

GOV = "FROZEN / EXACT / NO PROMOTION"

def check(ok, message):
    if not ok:
        raise RuntimeError(message)

def read(path):
    check(
        path.is_file() and not path.is_symlink(),
        "Missing or symlinked input: " + path.name
    )
    return path.read_bytes()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def axpy(target, other, factor):
    for key, value in other.items():
        new = target.get(key, 0) + factor * value
        if new:
            target[key] = new
        else:
            target.pop(key, None)

def primitive(vector):
    denominator = 1
    for value in vector.values():
        denominator = lcm(denominator, value.denominator)
    result = {
        key: int(value * denominator)
        for key, value in vector.items() if value
    }
    divisor = 0
    for value in result.values():
        divisor = gcd(divisor, abs(value))
    check(divisor > 0, "Unexpected zero relation")
    result = {key: value // divisor for key, value in result.items()}
    if result[min(result)] < 0:
        result = {key: -value for key, value in result.items()}
    return result

def main():
    start = time.time()
    output = Path(__file__).resolve().parent
    root = Path.home() / "AQARION_P2_D3_N3_hyatqR"
    expected_source = (
        "401dc37c8738ada493b481aeb6f0c0f2d"
        "84c2957441280c1c5ab547d5be17d3e"
    )

    manifest_raw = read(root / "MANIFEST_SHA256.json")
    manifest = json.loads(manifest_raw)
    names = {
        "p2_d3_n3.py",
        "D3_n3_degree4_QQ.json",
        "SUMMARY.json",
    }
    check(set(manifest) == names, "Unexpected manifest coverage")

    saved = {}
    for name in sorted(names):
        raw = read(root / name)
        check(digest(raw) == manifest[name], "Hash mismatch: " + name)
        saved[name] = raw

    summary = json.loads(saved["SUMMARY.json"])
    check(
        digest(saved["p2_d3_n3.py"])
        == summary["source_sha256"]
        == expected_source,
        "Source linkage mismatch"
    )
    check(summary["status"] == "PASS", "Input summary is not PASS")

    record = json.loads(saved["D3_n3_degree4_QQ.json"])
    variables = ["A", "C", "E0", "E1", "E2", "B0", "B1", "B2"]
    check(
        record["n"] == 3
        and record["indexing"] == "ZERO BASED"
        and record["variables"] == variables,
        "Unexpected matrix identification"
    )
    check(
        len(record["columns"]) == 9
        and len(record["row_labels"]) == 16
        and record["row_degrees"] == [3] * 16,
        "Unexpected matrix dimensions or shifts"
    )

    columns = []
    for column in record["columns"]:
        check(column["degree"] == 4, "Unexpected source shift")
        terms = defaultdict(int)
        for entry in column["entries"]:
            row = entry["row"]
            check(type(row) is int and 0 <= row < 16, "Invalid row")
            for mon, coefficient in entry["terms"]:
                mon = tuple(mon)
                check(
                    len(mon) == 8
                    and all(type(e) is int and e >= 0 for e in mon)
                    and sum(mon) == 1
                    and type(coefficient) is int,
                    "Invalid linear polynomial term"
                )
                terms[row, mon] += coefficient
        columns.append({key: value for key, value in terms.items() if value})

    quadratic = []
    for pair in combinations_with_replacement(range(8), 2):
        mon = [0] * 8
        for variable in pair:
            mon[variable] += 1
        quadratic.append(tuple(mon))
    check(len(quadratic) == 36, "Quadratic monomial count failure")

    unknowns = []
    images = []
    for column_index, column in enumerate(columns):
        for multiplier in quadratic:
            image = defaultdict(int)
            for (row, mon), coefficient in column.items():
                product = tuple(a + b for a, b in zip(mon, multiplier))
                image[row, product] += coefficient
            unknowns.append((column_index, multiplier))
            images.append({key: value for key, value in image.items() if value})

    check(len(images) == 324, "Expected 324 quadratic multiples")
    print("Solving relations among 324 quadratic D3 multiples", flush=True)

    pivots = {}
    relations = []

    for index, image in enumerate(images):
        residual = {key: Fraction(value) for key, value in image.items()}
        combination = {index: Fraction(1)}

        while residual:
            pivot = min(residual)
            if pivot not in pivots:
                scale = residual[pivot]
                pivots[pivot] = (
                    {key: value / scale for key, value in residual.items()},
                    {key: value / scale for key, value in combination.items()},
                )
                break
            base, base_combination = pivots[pivot]
            factor = residual[pivot]
            axpy(residual, base, -factor)
            axpy(combination, base_combination, -factor)
        else:
            relations.append(primitive(combination))

    rank = len(pivots)
    nullity = len(relations)
    check(rank + nullity == 324, "Rank-nullity failure")

    exported = []
    for number, relation in enumerate(relations):
        entries = defaultdict(lambda: defaultdict(int))
        for index, coefficient in relation.items():
            row, multiplier = unknowns[index]
            entries[row][multiplier] += coefficient

        composition = defaultdict(int)
        for row, polynomial in entries.items():
            for multiplier, coefficient in polynomial.items():
                for (target_row, mon), value in columns[row].items():
                    product = tuple(a + b for a, b in zip(mon, multiplier))
                    composition[target_row, product] += coefficient * value

        check(
            all(value == 0 for value in composition.values()),
            "Direct integer D3*D4 verification failed"
        )
        exported.append({
            "label": ["degree6_QQ_kernel_basis", number],
            "degree": 6,
            "entries": [
                {
                    "row": row,
                    "terms": [
                        [list(mon), coefficient]
                        for mon, coefficient in sorted(polynomial.items())
                        if coefficient
                    ],
                }
                for row, polynomial in sorted(entries.items())
            ],
        })

    matched = rank == 323 and nullity == 1
    result = {
        "n": 3,
        "indexing": "ZERO BASED",
        "variables": variables,
        "row_labels": [c["label"] for c in record["columns"]],
        "row_degrees": [4] * 9,
        "columns": exported,
        "scope": "Total-degree-six kernel of saved D3 over QQ",
    }
    (output / "D4_n3_degree6_candidates.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )

    source_hash = digest(Path(__file__).read_bytes())
    report = {
        "status": "EXPECTED_PATTERN_PASS" if matched else "PATTERN_MISMATCH",
        "governance": GOV,
        "source_sha256": source_hash,
        "input_d3_source_sha256": expected_source,
        "input_d3_matrix_sha256": digest(saved["D3_n3_degree4_QQ.json"]),
        "input_d3_manifest_sha256": digest(manifest_raw),
        "quadratic_multiple_count": 324,
        "rank_over_QQ": rank,
        "kernel_dimension_over_QQ": nullity,
        "integer_relations_verified": len(exported),
        "single_primitive_relation_spans_integral_degree6_kernel": nullity == 1,
        "degree6_exactness_at_F2": "NOT CHECKED",
        "global_kernel_generation": "NOT CHECKED",
        "complete_resolution": "NOT ESTABLISHED",
        "python": platform.python_version(),
        "elapsed_seconds": round(time.time() - start, 3),
    }
    (output / "SUMMARY.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    hashes = {
        path.name: digest(path.read_bytes())
        for path in sorted(output.iterdir())
        if path.is_file() and path.name != "MANIFEST_SHA256.json"
    }
    (output / "MANIFEST_SHA256.json").write_text(
        json.dumps(hashes, indent=2) + "\n"
    )

    print("D3 QUADRATIC MULTIPLE COUNT:", 324)
    print("D3 DEGREE-SIX RANK OVER QQ:", rank)
    print("DEGREE-SIX RELATION DIMENSION OVER QQ:", nullity)
    print("PRIMITIVE INTEGER RELATIONS VERIFIED:", len(exported))
    print("EXPECTED RANK 323 / NULLITY 1:", matched)
    if nullity == 1:
        print("Integral degree-six kernel of D3: generated by primitive relation")
    print("Degree-six exactness at F2: NOT CHECKED")
    print("Global generation: NOT CHECKED")
    print("SOURCE_SHA256=" + source_hash)
    print("NEW_RESEARCH_DIRECTORY=" + str(output))
    print("Preserved input package was read only.")
    print(GOV)
    return 0 if matched else 2

if __name__ == "__main__":
    raise SystemExit(main())
