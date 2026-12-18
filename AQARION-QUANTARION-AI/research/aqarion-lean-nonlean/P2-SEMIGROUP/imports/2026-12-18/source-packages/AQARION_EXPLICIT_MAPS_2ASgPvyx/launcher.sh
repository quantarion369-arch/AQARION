#!/usr/bin/env bash
(
set -u
set -o pipefail

command -v python3 >/dev/null 2>&1 || {
    echo "STOP: python3 is required"
    exit 127
}

WORK="$(mktemp -d "$HOME/AQARION_EXPLICIT_MAPS_XXXXXXXX")" || exit 1
export AQ_MAPS_WORK="$WORK"
cp "$HOME/aq_verify_explicit_maps.sh" "$WORK/launcher.sh" || exit 1

printf 'AUDIT_DIRECTORY=%s\n' "$WORK"
printf 'GOVERNANCE=FROZEN / EXACT / NO PROMOTION\n'
printf 'ARITHMETIC=INTEGER POLYNOMIALS; NO FLOATING POINT\n'

cat > "$WORK/verify.py" <<'AQ_PY_END'
import json
import os
import platform
import sys
import traceback
from collections import Counter
from itertools import combinations
from math import comb, prod
from pathlib import Path
from time import perf_counter

ROOT = Path(os.environ["AQ_MAPS_WORK"])

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")

# Polynomial format:
# {sorted tuple of variable names: integer coefficient}.
# Example: {("A","B1"):1, ("E2","E3"):-1}.
ONE = {():1}

def variable(name):
    return {(name,):1}

def negative(p):
    return {m:-c for m,c in p.items()}

def plus(*polynomials):
    result = {}
    for p in polynomials:
        for m,c in p.items():
            result[m] = result.get(m,0) + c
    return {m:c for m,c in result.items() if c}

def times(*polynomials):
    result = ONE
    for p in polynomials:
        following = {}
        for m,c in result.items():
            for t,d in p.items():
                exponent = tuple(sorted(m+t))
                following[exponent] = following.get(exponent,0)+c*d
        result = {m:c for m,c in following.items() if c}
    return result

def verify(n):
    need(n >= 3, "n must be at least 3")
    directory = ROOT / f"n{n}"
    directory.mkdir()
    start = perf_counter()

    ids = range(1,n+1)
    A, C = variable("A"), variable("C")
    E = {i:variable(f"E{i}") for i in ids}
    B = {i:variable(f"B{i}") for i in ids}

    def p(excluded):
        return times(*(E[i] for i in ids if i not in excluded))

    def h(i,j):
        return f"H{min(i,j)}_{max(i,j)}"

    def t(a,i,j,k):
        return f"T{a}_{i}_{j}_{k}"

    def vector(*terms):
        result = {}
        for coordinate, coefficient in terms:
            if coordinate == f"U{n}":
                continue
            result[coordinate] = plus(
                result.get(coordinate,{}), coefficient
            )
            if not result[coordinate]:
                del result[coordinate]
        return result

    def linear_combination(*terms):
        return vector(*[
            (coordinate,times(factor,coefficient))
            for factor,column in terms
            for coordinate,coefficient in column.items()
        ])

    def marker(coordinate, variable_name):
        return coordinate,(variable_name,)

    D1,D2,D3 = {},{},{}
    M1,M2,M3 = {},{},{}

    # ----------------------------------------------------------
    # D1.
    # ----------------------------------------------------------

    for i in ids:
        D1[f"F{i}"] = {
            "1":plus(times(A,B[i]),negative(p({i})))
        }
        M1[f"F{i}"] = ("1",next(iter(times(A,B[i]))))

        D1[f"G{i}"] = {
            "1":plus(times(E[i],B[i]),negative(times(A,C)))
        }
        M1[f"G{i}"] = ("1",next(iter(times(E[i],B[i]))))

    for i,j in combinations(ids,2):
        D1[h(i,j)] = {
            "1":plus(
                times(B[i],B[j]),
                negative(times(C,p({i,j})))
            )
        }
        M1[h(i,j)] = ("1",next(iter(times(B[i],B[j]))))

    # ----------------------------------------------------------
    # D2: U, V, W, T1, T2.
    # ----------------------------------------------------------

    for i in range(1,n):
        label = f"U{i}"
        D2[label] = vector(
            (f"F{i}",E[i]),
            (f"F{n}",negative(E[n])),
            (f"G{i}",negative(A)),
            (f"G{n}",A)
        )
        M2[label] = marker(f"F{i}",f"E{i}")

    for i in ids:
        for j in ids:
            if i == j:
                continue

            label = f"V{i}_{j}"
            D2[label] = vector(
                (h(i,j),A),
                (f"F{j}",negative(B[i])),
                (f"G{i}",negative(p({i,j})))
            )
            M2[label] = marker(f"F{j}",f"B{i}")

            label = f"W{i}_{j}"
            D2[label] = vector(
                (f"G{j}",B[i]),
                (h(i,j),negative(E[j])),
                (f"F{i}",C)
            )
            M2[label] = marker(f"G{j}",f"B{i}")

    for i,j,k in combinations(ids,3):
        cp = times(C,p({i,j,k}))

        label = t(1,i,j,k)
        D2[label] = vector(
            (h(i,j),B[k]),
            (h(j,k),negative(B[i])),
            (f"G{k}",cp),
            (f"G{i}",negative(cp))
        )
        M2[label] = marker(h(i,j),f"B{k}")

        label = t(2,i,j,k)
        D2[label] = vector(
            (h(i,k),B[j]),
            (h(j,k),negative(B[i])),
            (f"G{j}",cp),
            (f"G{i}",negative(cp))
        )
        M2[label] = marker(h(i,k),f"B{j}")

    def Lambda(i,j):
        return vector(
            (f"W{i}_{j}",E[i]),
            (f"W{j}_{i}",negative(E[j])),
            (f"U{i}",negative(C)),
            (f"U{j}",C)
        )

    def X(i,j):
        return vector(
            (f"U{j}",B[i]),
            (f"W{i}_{j}",A),
            (f"V{i}_{j}",E[j])
        )

    def emit(label, column, coordinate, variable_name):
        need(label not in D3, "Duplicate D3 label")
        D3[label] = column
        M3[label] = marker(coordinate,variable_name)

    # ----------------------------------------------------------
    # D3: first family.
    # ----------------------------------------------------------

    for i in ids:
        reference = n if i != n else n-1
        for j in ids:
            if j in (i,reference):
                continue
            emit(
                f"R_{i}_{j}",
                linear_combination(
                    (ONE,X(i,j)),
                    (negative(ONE),X(i,reference))
                ),
                f"V{i}_{j}",f"E{j}"
            )

    # ----------------------------------------------------------
    # D3: six triple families.
    # ----------------------------------------------------------

    for i,j,k in combinations(ids,3):
        suffix = f"{i}_{j}_{k}"
        pp = p({i,j,k})
        t1,t2 = t(1,i,j,k),t(2,i,j,k)

        emit(
            "RA1_"+suffix,
            linear_combination(
                (ONE,vector(
                    (t1,A),
                    (f"V{i}_{j}",negative(B[k])),
                    (f"V{k}_{j}",B[i])
                )),
                (pp,Lambda(i,k))
            ),
            t1,"A"
        )

        emit(
            "RA2_"+suffix,
            linear_combination(
                (ONE,vector(
                    (t2,A),
                    (f"V{i}_{k}",negative(B[j])),
                    (f"V{j}_{k}",B[i])
                )),
                (pp,Lambda(i,j))
            ),
            t2,"A"
        )

        emit(
            "RE1_"+suffix,
            vector(
                (t1,E[j]),
                (f"V{i}_{k}",negative(C)),
                (f"V{k}_{i}",C),
                (f"W{k}_{j}",negative(B[i])),
                (f"W{i}_{j}",B[k])
            ),
            t1,f"E{j}"
        )

        emit(
            "RE2_"+suffix,
            vector(
                (t2,E[k]),
                (f"V{i}_{j}",negative(C)),
                (f"V{j}_{i}",C),
                (f"W{j}_{k}",negative(B[i])),
                (f"W{i}_{k}",B[j])
            ),
            t2,f"E{k}"
        )

        emit(
            "RE3_"+suffix,
            vector(
                (t1,E[i]),
                (t2,negative(E[i])),
                (f"V{j}_{k}",negative(C)),
                (f"V{k}_{j}",C),
                (f"W{j}_{i}",B[k]),
                (f"W{k}_{i}",negative(B[j]))
            ),
            t1,f"E{i}"
        )

        emit(
            "RB_"+suffix,
            linear_combination(
                (ONE,vector(
                    (f"V{i}_{j}",B[k]),
                    (f"V{j}_{i}",negative(B[k])),
                    (f"V{i}_{k}",negative(B[j])),
                    (f"V{k}_{i}",B[j]),
                    (f"V{j}_{k}",B[i]),
                    (f"V{k}_{j}",negative(B[i]))
                )),
                (pp,Lambda(i,j)),
                (negative(pp),Lambda(i,k)),
                (pp,Lambda(j,k))
            ),
            f"V{i}_{j}",f"B{k}"
        )

    # ----------------------------------------------------------
    # D3: three quadruple families.
    # ----------------------------------------------------------

    for i,j,k,ell in combinations(ids,4):
        suffix = f"{i}_{j}_{k}_{ell}"
        cp = times(C,p({i,j,k,ell}))

        emit(
            "Q1_"+suffix,
            linear_combination(
                (ONE,vector(
                    (t(1,i,j,k),B[ell]),
                    (t(1,i,j,ell),negative(B[k])),
                    (t(1,j,k,ell),B[i]),
                    (t(2,j,k,ell),negative(B[i]))
                )),
                (negative(cp),Lambda(i,ell)),
                (cp,Lambda(i,k)),
                (cp,Lambda(k,ell))
            ),
            t(1,i,j,k),f"B{ell}"
        )

        emit(
            "Q2_"+suffix,
            linear_combination(
                (ONE,vector(
                    (t(2,i,j,k),B[ell]),
                    (t(1,i,k,ell),negative(B[j])),
                    (t(1,j,k,ell),B[i])
                )),
                (negative(cp),Lambda(i,ell)),
                (cp,Lambda(i,j)),
                (cp,Lambda(j,ell))
            ),
            t(2,i,j,k),f"B{ell}"
        )

        emit(
            "Q3_"+suffix,
            linear_combination(
                (ONE,vector(
                    (t(2,i,j,ell),B[k]),
                    (t(2,i,k,ell),negative(B[j])),
                    (t(2,j,k,ell),B[i])
                )),
                (negative(cp),Lambda(i,k)),
                (cp,Lambda(i,j)),
                (cp,Lambda(j,k))
            ),
            t(2,i,j,ell),f"B{k}"
        )

    # ----------------------------------------------------------
    # Direct compositions.
    # ----------------------------------------------------------

    def apply(mapping, column):
        for coordinate in column:
            need(
                coordinate in mapping,
                "Unknown coordinate: "+coordinate
            )
        return linear_combination(*[
            (coefficient,mapping[coordinate])
            for coordinate,coefficient in column.items()
        ])

    for label,column in D2.items():
        residual = apply(D1,column)
        need(not residual,
             f"D1D2 failed n={n}, column={label}: {residual!r}")

    for label,column in D3.items():
        residual = apply(D2,column)
        need(not residual,
             f"D2D3 failed n={n}, column={label}: {residual!r}")

    # ----------------------------------------------------------
    # Direct auxiliary-identity checks.
    # ----------------------------------------------------------

    for i in ids:
        for j in ids:
            if i == j:
                continue

            expected = vector(
                (f"G{j}",D1[f"G{i}"]["1"]),
                (f"G{i}",negative(D1[f"G{j}"]["1"]))
            )
            residual = linear_combination(
                (ONE,apply(D2,Lambda(i,j))),
                (negative(ONE),expected)
            )
            need(not residual,
                 f"Lambda failed n={n}, pair={i},{j}")

            expected = vector(
                (f"F{i}",times(A,C)),
                (f"F{n}",negative(times(B[i],E[n]))),
                (f"G{n}",times(A,B[i])),
                (f"G{i}",negative(p({i})))
            )
            residual = linear_combination(
                (ONE,apply(D2,X(i,j))),
                (negative(ONE),expected)
            )
            need(not residual,
                 f"X failed n={n}, pair={i},{j}")

    # ----------------------------------------------------------
    # Counts, weighted homogeneity and ordinary orders.
    # ----------------------------------------------------------

    need(len(D1)==2*n+comb(n,2), "D1 count failed")
    need(
        len(D2)==(n-1)+2*n*(n-1)+2*comb(n,3),
        "D2 count failed"
    )
    need(
        len(D3)==n*(n-2)+6*comb(n,3)+3*comb(n,4),
        "D3 count failed"
    )

    families = [
        "R","RA1","RA2","RE1","RE2","RE3","RB","Q1","Q2","Q3"
    ]
    family_counts = Counter(x.split("_")[0] for x in D3)
    need(
        [family_counts.get(x,0) for x in families]
        ==[n*(n-2)]+[comb(n,3)]*6+[comb(n,4)]*3,
        "D3 family counts failed"
    )

    degree1 = {
        label:2*n-4 if label.startswith("H") else n-1
        for label in D1
    }
    degree2 = {
        label:(
            n if label.startswith("U")
            else 3*n-6 if label.startswith("T")
            else 2*n-3
        )
        for label in D2
    }
    degree3 = {
        label:(
            2*n-2 if label.split("_")[0]=="R"
            else 4*n-8 if label.startswith("Q")
            else 3*n-5
        )
        for label in D3
    }

    weights = {"A":1,"C":n-2}
    weights.update({f"E{i}":1 for i in ids})
    weights.update({f"B{i}":n-2 for i in ids})

    def grading_check(mapping, source_degrees,
                      target_degrees, ordinary_minimum):
        for label,column in mapping.items():
            need(bool(column),"Zero candidate column")
            for coordinate,polynomial in column.items():
                need(coordinate in target_degrees,
                     "Unknown grading coordinate")
                for monomial,coefficient in polynomial.items():
                    need(isinstance(coefficient,int)
                         and coefficient!=0,
                         "Noninteger or zero coefficient")
                    need(len(monomial)>=ordinary_minimum,
                         "Unexpected low ordinary degree")
                    need(
                        sum(weights[x] for x in monomial)
                        +target_degrees[coordinate]
                        ==source_degrees[label],
                        "Weighted grading failed at "+label
                    )

    grading_check(D1,degree1,{"1":0},2)
    grading_check(D2,degree2,degree1,1)
    grading_check(D3,degree3,degree2,1)

    def distribution(terms):
        result = Counter()
        for degree,count in terms:
            if count:
                result[degree] += count
        return dict(result)

    need(
        dict(Counter(degree2.values()))==distribution([
            (n,n-1),(2*n-3,2*n*(n-1)),(3*n-6,2*comb(n,3))
        ]),
        "D2 degree distribution failed"
    )
    need(
        dict(Counter(degree3.values()))==distribution([
            (2*n-2,n*(n-2)),
            (3*n-5,6*comb(n,3)),
            (4*n-8,3*comb(n,4))
        ]),
        "D3 degree distribution failed"
    )

    # ----------------------------------------------------------
    # Integer selected-minor certificates.
    # No rational-rank computation.
    # ----------------------------------------------------------

    def certificate(mapping, markers, order, stage):
        row_index = {
            markers[label]:i for i,label in enumerate(order)
        }
        need(len(row_index)==len(order),
             stage+": selected coefficient rows repeat")

        diagonal = [0]*len(order)
        entries = []
        overlaps = []

        for column_number,label in enumerate(order):
            for coordinate,polynomial in mapping[label].items():
                for monomial,coefficient in polynomial.items():
                    row = row_index.get((coordinate,monomial))
                    if row is None:
                        continue

                    need(
                        row>=column_number,
                        stage+": nonzero above diagonal: "
                        +repr((order[row],label,coefficient))
                    )
                    entries.append([row,column_number,coefficient])

                    if row==column_number:
                        diagonal[row]=coefficient
                    else:
                        overlaps.append(
                            (order[row],label,coefficient)
                        )

        need(all(c in (-1,1) for c in diagonal),
             stage+": nonunit pivot")

        if stage in ("D1","D2"):
            need(not overlaps,
                 stage+": unexpected selected-marker collision")
        else:
            expected = {
                (
                    f"RB_{i}_{j}_{k}",
                    f"RA1_{i}_{j}_{k}",
                    -1
                )
                for i,j,k in combinations(ids,3)
            }
            need(
                len(overlaps)==len(expected)
                and set(overlaps)==expected,
                "D3 overlap pattern failed"
            )
            need(all(c==1 for c in diagonal),
                 "D3 expected all pivots +1")

        determinant = prod(diagonal)
        need(determinant in (-1,1),
             stage+": selected minor not unimodular")

        data = {
            "n":n,
            "stage":stage,
            "ring":"ZZ",
            "dimension":len(order),
            "column_order":order,
            "rows":[
                {
                    "candidate":label,
                    "coordinate":markers[label][0],
                    "coefficient_monomial":
                        list(markers[label][1])
                }
                for label in order
            ],
            "matrix_format":"sparse [row,column,integer]",
            "indices":"zero based",
            "entries":entries,
            "triangularity":"LOWER",
            "diagonal":diagonal,
            "determinant":determinant,
            "all_overlaps":[
                {
                    "row_candidate":row,
                    "column_candidate":column,
                    "coefficient":coefficient
                }
                for row,column,coefficient in overlaps
            ],
            "status":"PASS"
        }
        write(directory/f"{stage}_MARKER_CERTIFICATE.json",data)
        return {
            "size":len(order),
            "determinant":determinant,
            "overlaps":len(overlaps),
            "status":"PASS"
        }

    elimination_order = {
        family:i for i,family in enumerate([
            "Q1","Q2","Q3","RA1","RA2",
            "RE1","RE2","RE3","RB","R"
        ])
    }
    order3 = sorted(
        D3,
        key=lambda label:(
            elimination_order[label.split("_")[0]],
            tuple(map(int,label.split("_")[1:]))
        )
    )

    certificates = {
        "D1":certificate(D1,M1,list(D1),"D1"),
        "D2":certificate(D2,M2,list(D2),"D2"),
        "D3":certificate(D3,M3,order3,"D3")
    }

    # ----------------------------------------------------------
    # Export actual expanded polynomial maps.
    # ----------------------------------------------------------

    def export_map(filename,mapping,degrees,target_basis):
        write(directory/filename,{
            "n":n,
            "coefficient_ring":"ZZ",
            "monomial_format":"sorted list of variable names",
            "variable_weights":weights,
            "target_basis":target_basis,
            "anchor":f"U{n}=0; not a free-module basis element",
            "columns":[
                {
                    "label":label,
                    "weighted_degree":degrees[label],
                    "coordinates":[
                        {
                            "coordinate":coordinate,
                            "terms":[
                                {
                                    "monomial":list(monomial),
                                    "coefficient":coefficient
                                }
                                for monomial,coefficient
                                in sorted(polynomial.items())
                            ]
                        }
                        for coordinate,polynomial
                        in sorted(column.items())
                    ]
                }
                for label,column in mapping.items()
            ]
        })

    export_map("D1.json",D1,degree1,["1"])
    export_map("D2.json",D2,degree2,list(D1))
    export_map("D3.json",D3,degree3,list(D2))

    result = {
        "n":n,
        "status":"PASS",
        "D1_columns":len(D1),
        "D2_columns":len(D2),
        "D3_columns":len(D3),
        "D1_D2":"EXACT_ZERO_OVER_ZZ",
        "D2_D3":"EXACT_ZERO_OVER_ZZ",
        "Lambda":"PASS_ALL_DISTINCT_ORDERED_PAIRS",
        "X":"PASS_ALL_DISTINCT_ORDERED_PAIRS",
        "homogeneity":"PASS",
        "ordinary_orders":"D1>=2, D2>=1, D3>=1",
        "families":{
            family:family_counts.get(family,0)
            for family in families
        },
        "D2_degrees":{
            str(k):v for k,v
            in sorted(Counter(degree2.values()).items())
        },
        "D3_degrees":{
            str(k):v for k,v
            in sorted(Counter(degree3.values()).items())
        },
        "certificates":certificates,
        "seconds":round(perf_counter()-start,3),
        "scope":"Finite exact composition and integer-minor audit",
        "kernel_equality":"NOT_COMPUTED",
        "Betti_formulas":"NOT_PROVED_BY_THIS_SCRIPT",
        "uniformity":"NOT_FORMALLY_CERTIFIED"
    }
    write(directory/"RESULT.json",result)
    return result

def main():
    requested = list(map(int,sys.argv[1:])) if len(sys.argv)>1 else [
        3,4,5,6,7,8
    ]
    need(all(n>=3 for n in requested),"Every n must be >=3")
    need(len(set(requested))==len(requested),"Repeated n values")

    write(ROOT/"ENVIRONMENT.json",{
        "python":sys.version,
        "platform":platform.platform(),
        "dependencies":"Python standard library only",
        "requested_n":requested
    })

    results = []
    failure = None
    try:
        for n in requested:
            result = verify(n)
            results.append(result)
            print(
                f"n={n}: D2={result['D2_columns']} "
                f"D3={result['D3_columns']} "
                "COMPOSITIONS=PASS AUXILIARIES=PASS "
                "HOMOGENEITY=PASS",
                flush=True
            )
            for stage,cert in result["certificates"].items():
                print(
                    f"  {stage}: size={cert['size']} "
                    f"det={cert['determinant']} "
                    f"overlaps={cert['overlaps']} PASS",
                    flush=True
                )
    except Exception as exc:
        failure = repr(exc)
        traceback.print_exc()

    passed = failure is None and len(results)==len(requested)
    report = {
        "status":"PASS" if passed else "FAIL_OR_INCOMPLETE",
        "requested_n":requested,
        "results":results,
        "failure":failure,
        "frozen_receipts":"NOT_READ_OR_MODIFIED",
        "arithmetic":"Exact integer polynomial arithmetic",
        "verified":[
            "Direct D1D2 compositions",
            "Direct D2D3 compositions",
            "Lambda and X identities",
            "Column and family counts",
            "Weighted homogeneity",
            "Ordinary coefficient orders",
            "Explicit integer selected minors",
            "Every selected pivot is an integer unit",
            "Every selected-marker overlap",
            "Boundary cases n=3 and n=4 when included"
        ],
        "not_verified":[
            "Infinite all-n statement",
            "Betti dimension theorem",
            "Kernel generation without the stated Betti input",
            "Toric presentation",
            "Regular sequence transfer",
            "Integral exactness of the full complex",
            "Lean certification",
            "Novelty"
        ],
        "governance":"FROZEN / EXACT / NO PROMOTION"
    }
    write(ROOT/"FINAL-REPORT.json",report)

    print("\n=== INLINE FINAL RESULTS ===",flush=True)
    for result in results:
        print(json.dumps({
            "n":result["n"],
            "D2_columns":result["D2_columns"],
            "D3_columns":result["D3_columns"],
            "certificates":result["certificates"],
            "seconds":result["seconds"],
            "status":result["status"]
        },sort_keys=True),flush=True)

    print("PYTHON_AUDIT="+report["status"],flush=True)
    return 0 if passed else 1

if __name__=="__main__":
    raise SystemExit(main())
AQ_PY_END

python3 -u "$WORK/verify.py" "$@" 2>&1 | tee "$WORK/execution.log"
codes=("${PIPESTATUS[@]}")

export AQ_PY_RC="${codes[0]}"
export AQ_TEE_RC="${codes[1]}"

printf 'PYTHON_RC=%s\nTEE_RC=%s\n' \
    "$AQ_PY_RC" "$AQ_TEE_RC" > "$WORK/returncodes.txt"

python3 - <<'AQ_FINISH_END'
import hashlib
import json
import os
from pathlib import Path

root=Path(os.environ["AQ_MAPS_WORK"])
report_path=root/"FINAL-REPORT.json"

report=(
    json.loads(report_path.read_text())
    if report_path.is_file()
    else {"status":"FAIL_OR_INCOMPLETE"}
)

passed=(
    report.get("status")=="PASS"
    and os.environ["AQ_PY_RC"]=="0"
    and os.environ["AQ_TEE_RC"]=="0"
)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

files=sorted(
    path for path in root.rglob("*")
    if path.is_file() and path!=root/"SHA256SUMS"
)
manifest="".join(
    sha(path)+"  "+path.relative_to(root).as_posix()+"\n"
    for path in files
)
(root/"SHA256SUMS").write_text(manifest)

for line in manifest.splitlines():
    digest,name=line.split("  ",1)
    if sha(root/name)!=digest:
        raise RuntimeError("Receipt checksum failure: "+name)

print("\nNEW_RECEIPT_CHECKSUMS=PASS")
print("FROZEN_RECEIPTS=NOT_READ_OR_MODIFIED")
print("AUDIT_DIRECTORY="+str(root))
print("GOVERNANCE=FROZEN / EXACT / NO PROMOTION")
print(
    "FINAL_EXPLICIT_MAPS_AND_MARKERS="
    +("PASS" if passed else "FAIL_OR_INCOMPLETE")
)

raise SystemExit(0 if passed else 1)
AQ_FINISH_END

result=$?
printf '\nAUDIT DIRECTORY: %s\n' "$WORK"
exit "$result"
)
