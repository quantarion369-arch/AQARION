import hashlib
import itertools
import json
import os
import shutil
from collections import Counter
from pathlib import Path

src = Path(os.environ["AQ_SOURCE"]).resolve()
out = Path(os.environ["AQ_WORK"]).resolve()

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

manifest = src / "SHA256SUMS"
need(manifest.is_file(), "Missing original SHA256SUMS")
manifest_hash = sha(manifest)
verified = {}

for line in manifest.read_text().splitlines():
    if not line.strip():
        continue
    digest, separator, name = line.partition("  ")
    need(bool(separator) and len(digest) == 64,
         "Unrecognized checksum entry")
    if name.startswith("*"):
        name = name[1:]
    path = (src / name).resolve()
    need(path.is_relative_to(src) and path.is_file(),
         "Unsafe or missing input: " + name)
    need(sha(path) == digest, "Checksum failure: " + name)
    need(name not in verified, "Duplicate input: " + name)
    verified[name] = digest

inputs = out / "inputs"
inputs.mkdir()

for name, digest in verified.items():
    destination = inputs / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / name, destination)
    need(sha(destination) == digest, "Copy checksum failure: " + name)

shutil.copyfile(manifest, inputs / "SHA256SUMS")

required = ["candidate-column-ledger.json"] + [
    f"{stem}_n6_{field}_data.m2"
    for field in ("QQ", "F2")
    for stem in ("D1", "D2", "D3_minimal", "D3_schreyer")
]
for name in required:
    need(name in verified, "Required hashed input missing: " + name)

ledger = json.loads((inputs / "candidate-column-ledger.json").read_text())
ids = range(1, 7)
triples = list(itertools.combinations(ids, 3))
quads = list(itertools.combinations(ids, 4))

f1labels = (
    [f"f{i}" for i in ids]
    + [f"g{i}" for i in ids]
    + [f"h{i}_{j}" for i, j in itertools.combinations(ids, 2)]
)
labels = (
    [f"U_{i}" for i in range(1, 6)]
    + [
        f"{kind}_{i}_{j}"
        for kind in ("V", "W")
        for i in ids for j in ids if i != j
    ]
    + [
        f"T{kind}_{i}_{j}_{k}"
        for i, j, k in triples for kind in (1, 2)
    ]
)
variables = (
    ["a"] + [f"e{i}" for i in ids]
    + [f"b{i}" for i in ids] + ["c"]
)

need(ledger["n"] == 6, "Ledger n mismatch")
need(ledger["defining_generator_order"] == f1labels,
     "D1 basis ledger mismatch")
need([x["label"] for x in ledger["candidate_order"]] == labels,
     "D2 basis ledger mismatch")
need(
    [x["degree"] for x in ledger["candidate_order"]]
    == [6]*5 + [9]*60 + [12]*40,
    "D2 grading ledger mismatch",
)

def E(i):
    return f"e{i}"

def B(i):
    return f"b{i}"

def neg(x):
    return f"-({x})"

def mul(*xs):
    return "*".join(f"({x})" for x in xs) if xs else "1"

def P(excluded):
    return mul(*(E(i) for i in ids if i not in excluded))

def H(i, j):
    return f"h{min(i,j)}_{max(i,j)}"

def vector(*terms):
    result = {}
    for label, coefficient in terms:
        if label == "U_6":
            continue
        result.setdefault(label, []).append(coefficient)
    return result

def dense(columns, rowlabels):
    rows = []
    allowed = set(rowlabels)
    for column in columns:
        need(set(column).issubset(allowed), "Unknown matrix coordinate")
    for label in rowlabels:
        entries = []
        for column in columns:
            terms = column.get(label, [])
            entries.append(
                "+".join(f"({x})" for x in terms) if terms else "0"
            )
        rows.append("{" + ",".join(entries) + "}")
    return "{" + ",\n".join(rows) + "}"

def ml(value):
    if isinstance(value, list):
        return "{" + ",".join(ml(x) for x in value) + "}"
    return str(value)

def Lambda(i, j, factor):
    return [
        (f"W_{i}_{j}", mul(factor, E(i))),
        (f"W_{j}_{i}", neg(mul(factor, E(j)))),
        (f"U_{i}", neg(mul(factor, "c"))),
        (f"U_{j}", mul(factor, "c")),
    ]

def X(i, j, factor):
    return [
        (f"U_{j}", mul(factor, B(i))),
        (f"W_{i}_{j}", mul(factor, "a")),
        (f"V_{i}_{j}", mul(factor, E(j))),
    ]

d1polys = (
    [f"({mul('a',B(i))})-({P({i})})" for i in ids]
    + [f"({mul(E(i),B(i))})-a*c" for i in ids]
    + [
        f"({mul(B(i),B(j))})-({mul('c',P({i,j}))})"
        for i, j in itertools.combinations(ids, 2)
    ]
)
d1columns = [vector(("unit", p)) for p in d1polys]

d2columns = []
for label in labels:
    parts = label.split("_")
    kind = parts[0]
    ix = list(map(int, parts[1:]))
    i = ix[0]

    if kind == "U":
        col = vector(
            (f"f{i}", E(i)), ("f6", neg(E(6))),
            (f"g{i}", "-a"), ("g6", "a"),
        )
    elif kind == "V":
        j = ix[1]
        col = vector(
            (H(i,j), "a"),
            (f"f{j}", neg(B(i))),
            (f"g{i}", neg(P({i,j}))),
        )
    elif kind == "W":
        j = ix[1]
        col = vector(
            (f"g{j}", B(i)),
            (H(i,j), neg(E(j))),
            (f"f{i}", "c"),
        )
    else:
        i, j, k = ix
        cp = mul("c", P({i,j,k}))
        if kind == "T1":
            col = vector(
                (H(i,j), B(k)), (H(j,k), neg(B(i))),
                (f"g{k}", cp), (f"g{i}", neg(cp)),
            )
        else:
            col = vector(
                (H(i,k), B(j)), (H(j,k), neg(B(i))),
                (f"g{j}", cp), (f"g{i}", neg(cp)),
            )
    d2columns.append(col)

columns = []
metadata = []
markers = []
position = {label: i for i, label in enumerate(labels)}

def save(name, family, degree, col, coordinate, variable):
    columns.append(col)
    metadata.append({
        "label": name,
        "family": family,
        "degree": degree,
        "marker_coordinate": coordinate,
        "marker_variable": variable,
    })
    markers.append([position[coordinate], variables.index(variable)])

for i in ids:
    reference = 6 if i != 6 else 5
    for j in ids:
        if j in (i, reference):
            continue
        save(
            f"R_{i}_{j}", "R", 10,
            vector(*X(i,j,"1"), *X(i,reference,"-1")),
            f"V_{i}_{j}", E(j),
        )

for i, j, k in triples:
    p = P({i,j,k})

    save(
        f"RA1_{i}_{j}_{k}", "RA1", 13,
        vector(
            (f"T1_{i}_{j}_{k}", "a"),
            (f"V_{i}_{j}", neg(B(k))),
            (f"V_{k}_{j}", B(i)),
            *Lambda(i,k,p),
        ),
        f"T1_{i}_{j}_{k}", "a",
    )

    save(
        f"RA2_{i}_{j}_{k}", "RA2", 13,
        vector(
            (f"T2_{i}_{j}_{k}", "a"),
            (f"V_{i}_{k}", neg(B(j))),
            (f"V_{j}_{k}", B(i)),
            *Lambda(i,j,p),
        ),
        f"T2_{i}_{j}_{k}", "a",
    )

    save(
        f"RE1_{i}_{j}_{k}", "RE1", 13,
        vector(
            (f"T1_{i}_{j}_{k}", E(j)),
            (f"V_{i}_{k}", "-c"), (f"V_{k}_{i}", "c"),
            (f"W_{k}_{j}", neg(B(i))), (f"W_{i}_{j}", B(k)),
        ),
        f"T1_{i}_{j}_{k}", E(j),
    )

    save(
        f"RE2_{i}_{j}_{k}", "RE2", 13,
        vector(
            (f"T2_{i}_{j}_{k}", E(k)),
            (f"V_{i}_{j}", "-c"), (f"V_{j}_{i}", "c"),
            (f"W_{j}_{k}", neg(B(i))), (f"W_{i}_{k}", B(j)),
        ),
        f"T2_{i}_{j}_{k}", E(k),
    )

    save(
        f"RE3_{i}_{j}_{k}", "RE3", 13,
        vector(
            (f"T1_{i}_{j}_{k}", E(i)),
            (f"T2_{i}_{j}_{k}", neg(E(i))),
            (f"V_{j}_{k}", "-c"), (f"V_{k}_{j}", "c"),
            (f"W_{j}_{i}", B(k)), (f"W_{k}_{i}", neg(B(j))),
        ),
        f"T1_{i}_{j}_{k}", E(i),
    )

    save(
        f"RB_{i}_{j}_{k}", "RB", 13,
        vector(
            (f"V_{i}_{j}", B(k)), (f"V_{j}_{i}", neg(B(k))),
            (f"V_{i}_{k}", neg(B(j))), (f"V_{k}_{i}", B(j)),
            (f"V_{j}_{k}", B(i)), (f"V_{k}_{j}", neg(B(i))),
            *Lambda(i,j,p),
            *Lambda(i,k,neg(p)),
            *Lambda(j,k,p),
        ),
        f"V_{i}_{j}", B(k),
    )

for i, j, k, l in quads:
    cp = mul("c", P({i,j,k,l}))

    save(
        f"Q1_{i}_{j}_{k}_{l}", "Q1", 16,
        vector(
            (f"T1_{i}_{j}_{k}", B(l)),
            (f"T1_{i}_{j}_{l}", neg(B(k))),
            (f"T1_{j}_{k}_{l}", B(i)),
            (f"T2_{j}_{k}_{l}", neg(B(i))),
            *Lambda(i,l,neg(cp)),
            *Lambda(i,k,cp),
            *Lambda(k,l,cp),
        ),
        f"T1_{i}_{j}_{k}", B(l),
    )

    save(
        f"Q2_{i}_{j}_{k}_{l}", "Q2", 16,
        vector(
            (f"T2_{i}_{j}_{k}", B(l)),
            (f"T1_{i}_{k}_{l}", neg(B(j))),
            (f"T1_{j}_{k}_{l}", B(i)),
            *Lambda(i,l,neg(cp)),
            *Lambda(i,j,cp),
            *Lambda(j,l,cp),
        ),
        f"T2_{i}_{j}_{k}", B(l),
    )

    save(
        f"Q3_{i}_{j}_{k}_{l}", "Q3", 16,
        vector(
            (f"T2_{i}_{j}_{l}", B(k)),
            (f"T2_{i}_{k}_{l}", neg(B(j))),
            (f"T2_{j}_{k}_{l}", B(i)),
            *Lambda(i,k,neg(cp)),
            *Lambda(i,j,cp),
            *Lambda(j,k,cp),
        ),
        f"T2_{i}_{j}_{l}", B(k),
    )

families = [
    "R","RA1","RA2","RE1","RE2","RE3","RB","Q1","Q2","Q3"
]
counts = Counter(item["family"] for item in metadata)
need(
    [counts[x] for x in families]
    == [24,20,20,20,20,20,20,15,15,15],
    "Family count failure",
)
need(len(columns) == 189, "Column count failure")
need(len(set(map(tuple, markers))) == 189,
     "Selected marker coordinate repetition")
need(
    Counter(item["degree"] for item in metadata)
    == {10:24,13:120,16:45},
    "Candidate degree count failure",
)

blocks = [
    [i for i, item in enumerate(metadata) if item["family"] == family]
    for family in families
]

(out / "candidate-formula-ledger.json").write_text(
    json.dumps({
        "n":6,
        "columns":metadata,
        "family_counts":dict(counts),
        "governance":"FROZEN / EXACT / NO PROMOTION",
    }, indent=2) + "\n"
)
(out / "INPUT-PROVENANCE.json").write_text(
    json.dumps({
        "source":str(src),
        "manifest_sha256":manifest_hash,
        "verified_files":verified,
    }, indent=2) + "\n"
)

for field, base in (("QQ","QQ"), ("F2","ZZ/2")):
    script = (
        f"aqField=({base});\n"
        "aqRing=aqField[" + ",".join(variables)
        + ",Degrees=>{1,1,1,1,1,1,1,4,4,4,4,4,4,4}];\n"
    )
    script += r'''
aqRead=(aqName,aqTarget)->(
    load aqName;
    aqResult:=map(aqTarget,,matrixEntries);
    assert(degrees target aqResult==targetDegrees);
    assert(degrees source aqResult==sourceDegrees);
    aqResult
);
aqSave=(aqName,aqMatrix)->(
    aqHandle:=openOut aqName;
    aqHandle << "matrixEntries = "
        << toExternalString(entries aqMatrix) << ";" << endl;
    aqHandle << "targetDegrees = "
        << toExternalString(degrees target aqMatrix) << ";" << endl;
    aqHandle << "sourceDegrees = "
        << toExternalString(degrees source aqMatrix) << ";" << endl;
    close aqHandle;
);
'''
    for stem, dest, target in [
        ("D1","aqD1","aqRing^1"),
        ("D2","aqD2","source aqD1"),
        ("D3_minimal","aqArchived","source aqD2"),
        ("D3_schreyer","aqSchreyer","source aqD2"),
    ]:
        script += (
            f'{dest}=aqRead('
            f'"inputs/{stem}_n6_{field}_data.m2",{target});\n'
        )

    script += (
        "aqExpectedD1=map(aqRing^1,,"
        + dense(d1columns,["unit"]) + ");\n"
        "assert(aqD1==aqExpectedD1);\n"
        "aqExpectedD2=map(source aqD1,,"
        + dense(d2columns,f1labels) + ");\n"
        "assert(aqD2==aqExpectedD2);\n"
        "assert(degrees source aqD2=="
        + ml([[6]]*5 + [[9]]*60 + [[12]]*40) + ");\n"
        "aqCandidate=map(source aqD2,,"
        + dense(columns,labels) + ");\n"
        "aqExpectedDegrees="
        + ml([[x["degree"]] for x in metadata]) + ";\n"
        "aqMarkerPairs=" + ml(markers) + ";\n"
        "aqFamilyBlocks=" + ml(blocks) + ";\n"
    )

    script += r'''
assert(numColumns aqD1==27);
assert(numColumns aqD2==105);
assert(numColumns aqArchived==189);
assert(numColumns aqSchreyer==189);
assert(numColumns aqCandidate==189);
assert(isHomogeneous aqD1);
assert(isHomogeneous aqD2);
assert(isHomogeneous aqArchived);
assert(isHomogeneous aqSchreyer);
assert(isHomogeneous aqCandidate);
assert(aqD1*aqD2==0);
assert(aqD2*aqArchived==0);
assert(aqD2*aqSchreyer==0);
assert(aqD2*aqCandidate==0);
assert(degrees source aqCandidate==aqExpectedDegrees);
assert(sort(degrees source aqArchived)==sort(aqExpectedDegrees));
assert(sort(degrees source aqSchreyer)==sort(aqExpectedDegrees));
print("EXACT_LEDGER_AND_SAVED_MATRICES_PASS @FIELD@");
print("CANDIDATE_IDENTITIES_PASS @FIELD@");

assert(numColumns(mingens(image aqD2))==105);
aqVariables=flatten entries vars aqRing;
aqAtZero=map(
    aqField,aqRing,
    apply(aqVariables,aqVariable->0_aqField)
);
assert(
    all(flatten entries aqCandidate,aqEntry->aqAtZero(aqEntry)==0)
);
aqMarkerMatrix=matrix(
    aqField,
    apply(
        aqMarkerPairs,
        aqPair->apply(
            toList(0..188),
            aqColumn->aqAtZero(
                diff(
                    aqVariables#(aqPair#1),
                    aqCandidate_(aqPair#0,aqColumn)
                )
            )
        )
    )
);
assert(numRows aqMarkerMatrix==189);
assert(numColumns aqMarkerMatrix==189);
assert(rank aqMarkerMatrix==189);
aqSave("marker_matrix_@FIELD@_data.m2",aqMarkerMatrix);
print("LINEAR_MARKER_RANK_189_PASS @FIELD@");

assert(
    apply(aqFamilyBlocks,aqBlock->#aqBlock)
    =={24,20,20,20,20,20,20,15,15,15}
);
scan(
    toList(0..2),
    aqQIndex->(
        aqIndices:=aqFamilyBlocks#(7+aqQIndex);
        aqBlock:=submatrix(aqCandidate,,aqIndices);
        assert(numColumns aqBlock==15);
        assert(
            all(degrees source aqBlock,aqDegree->aqDegree=={16})
        );
        assert(aqD2*aqBlock==0);
        aqSave(
            "Q"|toString(aqQIndex+1)|"_@FIELD@_data.m2",
            aqBlock
        );
    )
);
print("DEGREE16_SPLIT_15_15_15_PASS @FIELD@");

aqArchivedFromCandidate=aqArchived//aqCandidate;
assert(aqCandidate*aqArchivedFromCandidate==aqArchived);
aqCandidateFromArchived=aqCandidate//aqArchived;
assert(aqArchived*aqCandidateFromArchived==aqCandidate);
aqSave(
    "archived_from_candidate_@FIELD@_data.m2",
    aqArchivedFromCandidate
);
aqSave(
    "candidate_from_archived_@FIELD@_data.m2",
    aqCandidateFromArchived
);
print("BIDIRECTIONAL_RECONSTRUCTION_PASS @FIELD@");

print("DIRECT_KERNEL_COMPARISON_START @FIELD@");
aqFullKernel=ker aqD2;
assert(isSubset(image aqArchived,aqFullKernel));
assert(isSubset(aqFullKernel,image aqArchived));
assert(isSubset(image aqCandidate,aqFullKernel));
assert(isSubset(aqFullKernel,image aqCandidate));
aqMinimalKernel=mingens aqFullKernel;
assert(numColumns aqMinimalKernel==189);
assert(
    sort(degrees source aqMinimalKernel)
    ==sort(aqExpectedDegrees)
);
aqSave("D3_candidate_@FIELD@_data.m2",aqCandidate);
print("KERNEL_EQUALITY_AND_MINIMALITY_PASS @FIELD@");
print("THIRD_BETTI_DEGREES @FIELD@");
print(tally(degrees source aqMinimalKernel));
print("AQARION_EXPLICIT_D3_AUDIT_PASS n=6 field=@FIELD@");
exit 0;
'''.replace("@FIELD@",field)

    (out / f"check_{field}.m2").write_text(script)

print("INPUT_SHA=PASS")
print("EXACT_LEDGER_ORDER=PASS")
print("GENERATED_COLUMNS=189")
print("FAMILY_COUNTS=" + json.dumps(dict(counts),sort_keys=True))
print("CHECKER_GENERATION=PASS")
