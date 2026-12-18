#!/usr/bin/env python3
import hashlib
import json
import math
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
HOME = Path.home()
ROOT2 = HOME / "AQARION_P2_D2_INLINE_ank8ggn6"
ROOT3 = HOME / "AQARION_P2_D3_N3_hyatqR"
ROOT4 = HOME / "AQARION_P2_D4_N3_DEG6_dfeDol"

VARIABLES = ["A", "C", "E0", "E1", "E2", "B0", "B1", "B2"]
receipt = {
    "status": "INCOMPLETE",
    "governance": "FROZEN / EXACT / NO PROMOTION",
    "inputs": [],
    "checks": {},
    "limitations": [
        "Manifest checks establish local consistency, not historical authentication.",
        "No global exactness, uniform Betti theorem, or regularity proof is certified.",
        "No large strand rank or kernel extraction is performed."
    ]
}

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read_bytes(path):
    require(path.is_file() and not path.is_symlink(),
            "Missing or symlinked file: " + str(path))
    return path.read_bytes()

def verified_json(root, name):
    require(root.is_dir() and not root.is_symlink(),
            "Missing or symlinked input directory: " + str(root))
    manifest_raw = read_bytes(root / "MANIFEST_SHA256.json")
    manifest = json.loads(manifest_raw)
    require(isinstance(manifest, dict), "Unsupported manifest format")
    require(name in manifest and isinstance(manifest[name], str),
            "Missing plain SHA-256 manifest entry: " + name)
    raw = read_bytes(root / name)
    actual = sha(raw)
    require(actual == manifest[name], "Manifest mismatch: " + name)
    receipt["inputs"].append({
        "path": str(root / name),
        "sha256": actual,
        "manifest_sha256": sha(manifest_raw),
        "local_manifest_match": True
    })
    return json.loads(raw)

def polynomial(terms):
    result = {}
    for mon, coefficient in terms:
        require(isinstance(mon, list) and len(mon) == 8,
                "Invalid exponent vector")
        require(all(type(x) is int and x >= 0 for x in mon),
                "Nonintegral or negative exponent")
        require(type(coefficient) is int, "Noninteger coefficient")
        key = tuple(mon)
        result[key] = result.get(key, 0) + coefficient
    return {m: c for m, c in result.items() if c}

def add(p, q, scale=1):
    result = p.copy()
    for mon, coefficient in q.items():
        result[mon] = result.get(mon, 0) + scale * coefficient
        if result[mon] == 0:
            del result[mon]
    return result

def multiply(p, q):
    result = {}
    for a, c in p.items():
        for b, d in q.items():
            mon = tuple(x + y for x, y in zip(a, b))
            result[mon] = result.get(mon, 0) + c * d
    return {m: c for m, c in result.items() if c}

def column_matrix(record, rows, columns, entry_degree):
    require(record.get("n") == 3, "Wrong n")
    require(record.get("variables") == VARIABLES, "Variable-order mismatch")
    require(record.get("indexing") == "ZERO BASED", "Indexing mismatch")
    require(len(record.get("row_labels", [])) == rows,
            "Unexpected row-label count")
    require(len(record.get("columns", [])) == columns,
            "Unexpected column count")
    matrix = []
    for col in record["columns"]:
        result = {}
        require(isinstance(col.get("entries"), list), "Missing entries")
        for entry in col["entries"]:
            row = entry["row"]
            require(type(row) is int and 0 <= row < rows, "Invalid row")
            result[row] = add(
                result.get(row, {}), polynomial(entry["terms"]))
        result = {r: p for r, p in result.items() if p}
        require(result, "Zero differential column")
        require(all(sum(mon) == entry_degree
                    for p in result.values() for mon in p),
                "Unexpected homogeneous entry degree")
        matrix.append(result)
    return matrix

def compose(left, right):
    for j, column in enumerate(right):
        result = {}
        for middle, coefficient in column.items():
            require(0 <= middle < len(left), "Composition index mismatch")
            for row, p in left[middle].items():
                result[row] = add(
                    result.get(row, {}), multiply(p, coefficient))
        result = {r: p for r, p in result.items() if p}
        require(not result, "Nonzero composition at column " + str(j))
    return {"columns_checked": len(right), "zero_over_Z": True}

def monomial(*indices):
    exponents = [0] * 8
    for i in indices:
        exponents[i] += 1
    return {tuple(exponents): 1}

def difference(a, b):
    return add(a, b, -1)

try:
    require(ROOT3.is_dir() and not ROOT3.is_symlink(),
            "Missing or symlinked D3 directory")
    candidates = []
    for path in sorted(ROOT3.glob("*.json")):
        if path.is_symlink() or path.stat().st_size > 20000000:
            continue
        try:
            record = json.loads(read_bytes(path))
        except (ValueError, UnicodeError):
            continue
        if (isinstance(record, dict)
            and record.get("n") == 3
            and isinstance(record.get("columns"), list)
            and len(record["columns"]) == 9
            and isinstance(record.get("row_labels"), list)
            and len(record["row_labels"]) == 16):
            candidates.append(path.name)

    receipt["D3_candidates"] = candidates
    require(len(candidates) == 1,
            "Need exactly one D3 candidate; found " + repr(candidates))

    R2 = verified_json(ROOT2, "D2_n3.json")
    R3 = verified_json(ROOT3, candidates[0])
    R4 = verified_json(ROOT4, "D4_n3_degree6_candidates.json")

    D2 = column_matrix(R2, 9, 16, 1)
    D3 = column_matrix(R3, 16, 9, 1)
    D4 = column_matrix(R4, 9, 1, 2)

    require(R3["row_labels"] ==
            [c["label"] for c in R2["columns"]],
            "D3 rows do not match saved D2 column labels")
    require(R4["row_labels"] ==
            [c["label"] for c in R3["columns"]],
            "D4 rows do not match saved D3 column labels")
    receipt["checks"]["basis_label_linkage"] = True

    expected_labels = (
        [["F", i] for i in range(3)]
        + [["G", i] for i in range(3)]
        + [["H", 0, 1], ["H", 0, 2], ["H", 1, 2]]
    )
    require(R2["row_labels"] == expected_labels,
            "Unexpected D1 generator order")

    g = []
    for i in range(3):
        others = [2 + j for j in range(3) if j != i]
        g.append(difference(monomial(*others), monomial(0, 5 + i)))
    for i in range(3):
        g.append(difference(monomial(2 + i, 5 + i), monomial(0, 1)))
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        k = 3 - i - j
        g.append(difference(monomial(5 + i, 5 + j),
                            monomial(1, 2 + k)))

    require("generators" in R2 and len(R2["generators"]) == 9,
            "Missing saved D1 generators")
    require([polynomial(t) for t in R2["generators"]] == g,
            "Saved generators differ from canonical presentation")
    D1 = [{0: p} for p in g]

    for name, left, right in [
        ("D1_D2", D1, D2),
        ("D2_D3", D2, D3),
        ("D3_D4", D3, D4)
    ]:
        receipt["checks"][name] = compose(left, right)
        print(name + ": ZERO OVER Z")

    r = [D4[0].get(i, {}) for i in range(9)]
    expected_r = [
        add({}, g[6], -1),
        add({}, g[8], -1),
        g[7],
        g[3],
        difference(g[5], g[3]),
        add({}, g[0], -1),
        difference(g[4], g[5]),
        g[1],
        add({}, g[2], -1)
    ]
    require(r == expected_r, "Saved D4 recombination mismatch")

    recovered = [
        add({}, r[5], -1), r[7], add({}, r[8], -1),
        r[3], add(add(r[3], r[4]), r[6]), add(r[3], r[4]),
        add({}, r[0], -1), r[2], add({}, r[1], -1)
    ]
    require(recovered == g, "Inverse polynomial recombination failed")
    receipt["checks"]["saved_D4_entry_ideal_equals_I"] = True

    gcd_coefficients = 0
    for p in r:
        for coefficient in p.values():
            gcd_coefficients = math.gcd(gcd_coefficients, abs(coefficient))
    require(gcd_coefficients == 1, "D4 is not coefficient-primitive")
    receipt["checks"]["D4_coefficient_gcd"] = gcd_coefficients
    print("SAVED D4: RECOMBINATION AND PRIMITIVITY PASS")

    coefficient_rows = {}
    for j, col in enumerate(D3):
        for row, p in col.items():
            for mon, coefficient in p.items():
                key = (row, mon)
                coefficient_rows.setdefault(key, [0] * 9)[j] = coefficient

    witnesses = {}
    for key, values in sorted(coefficient_rows.items()):
        support = [j for j, value in enumerate(values) if value]
        if len(support) == 1 and abs(values[support[0]]) == 1:
            witnesses.setdefault(support[0], (key, values[support[0]]))

    if len(witnesses) == 9:
        sign = 1
        selected = []
        for j in range(9):
            (row, mon), value = witnesses[j]
            sign *= value
            selected.append({
                "column": j, "D2_coordinate": row,
                "monomial": list(mon), "diagonal_entry": value
            })
        receipt["checks"]["D3_unit_coordinate_minor"] = {
            "status": "VERIFIED",
            "determinant": sign,
            "selected_rows_in_column_order": selected
        }
        print("D3 DEGREE-FOUR ACTUAL DIAGONAL UNIT MINOR: PASS")
    else:
        receipt["checks"]["D3_unit_coordinate_minor"] = {
            "status": "NOT_LOCATED_BY_SINGLETON_SEARCH",
            "covered_columns": sorted(witnesses),
            "meaning": "Inconclusive; not a dependence or saturation failure."
        }
        print("D3 UNIT MINOR: NOT LOCATED BY THIS LIMITED SEARCH")

    receipt["status"] = "SCOPED_CHECKS_PASS"
    print("POLYNOMIAL COMPLEX AND SAVED RECOMBINATION: PASS")

except Exception as error:
    receipt["status"] = "STOPPED"
    receipt["error"] = str(error)
    print("STOP:", error)

finally:
    receipt["verifier_sha256"] = sha(Path(__file__).read_bytes())
    target = OUT / "RECEIPT.json"
    target.write_text(json.dumps(receipt, indent=2) + "\n")
    print("OUTPUT_DIRECTORY=" + str(OUT))
    print("No preserved input files were modified.")
    print("FROZEN / EXACT / NO PROMOTION")

sys.exit(0 if receipt["status"] == "SCOPED_CHECKS_PASS" else 1)
