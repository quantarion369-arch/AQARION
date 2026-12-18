import hashlib
import itertools
import json
import os
import re
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
from time import perf_counter

ROOT = Path(os.environ["AQ_WORK"]).resolve()
FIELDS = (0, 2, 3, 32003)
FIELD_NAMES = {0:"QQ", 2:"F2", 3:"F3", 32003:"F32003"}

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save_json(name, value):
    (ROOT/name).write_text(json.dumps(value, indent=2)+"\n")

def clean(poly):
    return {d:c for d,c in sorted(poly.items()) if c}

def beta(n, k):
    if k == 0:
        return {0:1}
    if k == n+1:
        return {n*(n-1):1}
    d = n-2
    out = defaultdict(int)
    if k >= 2:
        out[(k-1)*d+2] += (n-k+1)*comb(n,k-2)
    out[k*d+1] += 2*(n-k+1)*comb(n,k-1)
    if k+1 <= n:
        out[(k+1)*d] += k*comb(n,k+1)
    return clean(out)

def poly_add(*polys):
    out = defaultdict(int)
    for p in polys:
        for d,c in p.items():
            out[d] += c
    return clean(out)

def poly_mul(*polys):
    out = {0:1}
    for p in polys:
        nxt = defaultdict(int)
        for a,c in out.items():
            for b,e in p.items():
                nxt[a+b] += c*e
        out = clean(nxt)
    return out

def binomial_power(step, power):
    return {
        step*j: (-1)**j*comb(power,j)
        for j in range(power+1)
    }

def numerator_from_faces(n):
    # Independent face enumeration, with deg E=1 and deg B=n-2.
    d = n-2
    pieces = []
    for a in range(n-1):
        pieces.append(poly_mul(
            {a:comb(n,a)},
            binomial_power(1,n-a),
            binomial_power(d,n),
        ))
        pieces.append(poly_mul(
            {a+d:n*comb(n-1,a)},
            binomial_power(1,n-a),
            binomial_power(d,n-1),
        ))
    return poly_add(*pieces)

def numerator_from_betti(n):
    pieces = []
    for k in range(n+2):
        pieces.append({
            degree:(-1)**k*count
            for degree,count in beta(n,k).items()
        })
    return poly_add(*pieces)

def rank_sparse(columns, characteristic):
    basis = {}
    for column in columns:
        if characteristic:
            v = {
                i:int(c)%characteristic
                for i,c in column.items()
                if int(c)%characteristic
            }
        else:
            v = {
                i:Fraction(c)
                for i,c in column.items()
                if c
            }

        while v:
            pivot = min(v)
            if pivot not in basis:
                lead = v[pivot]
                if characteristic:
                    inverse = pow(lead,-1,characteristic)
                    basis[pivot] = {
                        i:c*inverse%characteristic
                        for i,c in v.items()
                    }
                else:
                    basis[pivot] = {
                        i:c/lead for i,c in v.items()
                    }
                break

            factor = v[pivot]
            for i,c in basis[pivot].items():
                value = v.get(i,0)-factor*c
                if characteristic:
                    value %= characteristic
                if value:
                    v[i] = value
                else:
                    v.pop(i,None)
    return len(basis)

def mask_tuple(mask):
    return tuple(
        i for i in range(mask.bit_length())
        if mask>>i & 1
    )

def reduced_homology(face_masks, characteristic):
    # The void complex has no homology here.
    if not face_masks:
        return {}

    levels = defaultdict(list)
    for mask in face_masks:
        face = mask_tuple(mask)
        levels[len(face)-1].append(face)

    maximum = max(levels)
    if maximum == -1:
        return {-1:1}

    # Nonempty complex: augmented boundary C_0 -> C_-1 has rank 1.
    ranks = {0:1}
    for p in range(1,maximum+1):
        rows = {
            face:i for i,face in enumerate(levels[p-1])
        }
        columns = []
        for face in levels[p]:
            column = {}
            for j in range(len(face)):
                subface = face[:j]+face[j+1:]
                need(subface in rows, "Face closure failure")
                column[rows[subface]] = (-1)**j
            columns.append(column)
        ranks[p] = rank_sparse(columns,characteristic)

    homology = {}
    for p in range(maximum+1):
        dimension = (
            len(levels[p])
            - ranks.get(p,0)
            - ranks.get(p+1,0)
        )
        need(dimension >= 0, "Negative homology dimension")
        if dimension:
            homology[p] = dimension
    return homology

def literal_faces(n):
    faces = set()
    for bi in [None]+list(range(n)):
        allowed = [
            i for i in range(n)
            if bi is None or i != bi
        ]
        for size in range(n-1):
            for es in itertools.combinations(allowed,size):
                mask = sum(1<<i for i in es)
                if bi is not None:
                    mask |= 1<<(n+bi)
                faces.add(mask)
    return sorted(faces)

def minimal_nonfaces(n):
    all_e = (1<<n)-1
    return (
        [all_e ^ (1<<i) for i in range(n)]
        + [(1<<i)|(1<<(n+i)) for i in range(n)]
        + [
            (1<<(n+i))|(1<<(n+j))
            for i,j in itertools.combinations(range(n),2)
        ]
    )

def check_boundary_squared(faces):
    face_set = set(faces)
    for mask in faces:
        vertices = mask_tuple(mask)
        for vertex in vertices:
            need(
                mask ^ (1<<vertex) in face_set,
                "Global face closure failure",
            )
        if len(vertices) < 2:
            continue
        second_boundary = defaultdict(int)
        for i in range(len(vertices)):
            first = vertices[:i]+vertices[i+1:]
            for j in range(len(first)):
                second = first[:j]+first[j+1:]
                second_boundary[second] += (-1)**(i+j)
        need(
            all(c==0 for c in second_boundary.values()),
            "Boundary squared is nonzero",
        )

def expected_support_homology(n, support):
    if support == 0:
        return {-1:1}

    T = {i for i in range(n) if support>>i & 1}
    U = {i for i in range(n) if support>>(n+i) & 1}
    a,b = len(T),len(U)

    if a == 0:
        return {0:b-1} if b >= 2 else {}
    if a == 1 and next(iter(T)) in U:
        return {0:1}
    if a == n-1 and U.issubset(T):
        return {n-3:1}
    if a == n:
        if b <= n-2:
            return {n-3:n-1-b}
        if b == n:
            return {n-2:1}
    return {}

def dual_link_faces(support, nonfaces):
    # Directly build the dual link from contained minimal nonfaces.
    contained = [
        g for g in nonfaces if g & support == g
    ]
    if not contained:
        return []

    faces = []
    tau = support
    while True:
        if any(tau & g == 0 for g in contained):
            faces.append(tau)
        if tau == 0:
            break
        tau = (tau-1) & support
    return faces

def record_betti(table, n, support, homology):
    size = support.bit_count()
    weight = sum(
        1 if vertex < n else n-2
        for vertex in range(2*n)
        if support>>vertex & 1
    )
    for p,dimension in homology.items():
        stage = size-p-1
        need(stage >= 0, "Negative Hochster stage")
        table.setdefault(stage,defaultdict(int))[weight] += dimension

def run_topology():
    reports = []
    for n in range(3,7):
        faces = literal_faces(n)
        nonfaces = minimal_nonfaces(n)
        check_boundary_squared(faces)

        # Independent membership comparison against the literal ideal.
        face_set = set(faces)
        for support in range(1<<(2*n)):
            allowed = not any(
                support & g == g for g in nonfaces
            )
            need(
                (support in face_set) == allowed,
                f"Literal ideal/face mismatch n={n}",
            )

        for characteristic in FIELDS:
            start = perf_counter()
            actual = {}
            dual_actual = {0:{0:1}}
            supports = 0

            for support in range(1<<(2*n)):
                induced = [
                    face for face in faces
                    if face & support == face
                ]
                homology = reduced_homology(
                    induced,characteristic
                )
                expected = expected_support_homology(n,support)
                need(
                    homology == expected,
                    f"Support classification mismatch: "
                    f"n={n}, field={characteristic}, "
                    f"support={support}, got={homology}, "
                    f"expected={expected}",
                )
                record_betti(actual,n,support,homology)

                if n <= 5 and support:
                    link = dual_link_faces(support,nonfaces)
                    dual_homology = reduced_homology(
                        link,characteristic
                    )
                    expected_dual = {
                        support.bit_count()-p-3:dimension
                        for p,dimension in homology.items()
                    }
                    need(
                        dual_homology == expected_dual,
                        f"Alexander-dual link mismatch: "
                        f"n={n}, field={characteristic}, "
                        f"support={support}, got={dual_homology}, "
                        f"expected={expected_dual}",
                    )
                    weight = sum(
                        1 if vertex<n else n-2
                        for vertex in range(2*n)
                        if support>>vertex & 1
                    )
                    for p,dimension in dual_homology.items():
                        stage = p+2
                        need(stage >= 1,"Invalid dual stage")
                        dual_actual.setdefault(
                            stage,defaultdict(int)
                        )[weight] += dimension
                supports += 1

            for k in range(n+2):
                need(
                    clean(actual.get(k,{})) == beta(n,k),
                    f"Betti mismatch n={n}, "
                    f"field={characteristic}, stage={k}",
                )
                if n <= 5:
                    need(
                        clean(dual_actual.get(k,{})) == beta(n,k),
                        f"Dual Betti mismatch n={n}, "
                        f"field={characteristic}, stage={k}",
                    )

            report = {
                "n":n,
                "field":FIELD_NAMES[characteristic],
                "induced_supports_checked":supports,
                "literal_homology":"PASS",
                "support_classification":"PASS",
                "all_betti_stages":"PASS",
                "dual_links":"PASS" if n<=5 else "NOT_REQUESTED",
                "actual_totals":[
                    sum(actual.get(k,{}).values())
                    for k in range(n+2)
                ],
                "seconds":round(perf_counter()-start,3),
            }
            reports.append(report)
            print(
                "TOPOLOGY_PASS "
                + json.dumps(report,sort_keys=True),
                flush=True,
            )
    return reports

def check_formula_identities():
    for n in range(3,31):
        shift = n*(n-1)
        for k in range(n+2):
            mirrored = {
                shift-degree:count
                for degree,count in beta(n,k).items()
            }
            need(
                mirrored == beta(n,n+1-k),
                f"Self-duality mismatch n={n}, k={k}",
            )
        need(
            numerator_from_faces(n) == numerator_from_betti(n),
            f"Independent numerator mismatch n={n}",
        )
    return {
        "range":"n=3..30",
        "self_duality":"PASS",
        "face_derived_vs_betti_numerator":"PASS",
        "scope":"Finite exact identity checks, not an all-n proof",
    }

def snapshot(source, name):
    source = Path(source).resolve()
    manifest = source/"SHA256SUMS"
    need(manifest.is_file(),"Missing manifest: "+str(manifest))
    destination = ROOT/name
    destination.mkdir()
    entries = {}

    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        digest,separator,relative = line.partition("  ")
        need(bool(separator) and len(digest)==64,
             "Malformed manifest entry")
        if relative.startswith("*"):
            relative = relative[1:]
        path = (source/relative).resolve()
        need(
            path.is_relative_to(source) and path.is_file(),
            "Unsafe/missing receipt entry: "+relative,
        )
        need(relative not in entries,"Duplicate receipt entry")
        need(sha(path)==digest,"Receipt checksum failed: "+str(path))
        target = destination/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(path.read_bytes())
        need(sha(target)==digest,"Snapshot checksum failed")
        entries[relative] = digest

    (destination/"SHA256SUMS").write_bytes(manifest.read_bytes())
    return {
        "source":str(source),
        "manifest_sha256":sha(manifest),
        "files":entries,
    }

def m2list(value):
    if isinstance(value,list):
        return "{"+",".join(m2list(x) for x in value)+"}"
    return str(value)

def presentation(n):
    es = [f"e{i}" for i in range(1,n+1)]
    bs = [f"b{i}" for i in range(1,n+1)]
    def prod(xs):
        return "*".join(xs) if xs else "1"
    p = lambda excluded: prod([
        es[i-1] for i in range(1,n+1)
        if i not in excluded
    ])
    toric = (
        [f"a*b{i}-({p({i})})" for i in range(1,n+1)]
        + [f"e{i}*b{i}-a*c" for i in range(1,n+1)]
        + [
            f"b{i}*b{j}-c*({p({i,j})})"
            for i,j in itertools.combinations(range(1,n+1),2)
        ]
    )
    monomial = (
        [p({i}) for i in range(1,n+1)]
        + [f"e{i}*b{i}" for i in range(1,n+1)]
        + [
            f"b{i}*b{j}"
            for i,j in itertools.combinations(range(1,n+1),2)
        ]
    )
    return es,bs,toric,monomial

CASES = []

def add_case(name, text, timeout):
    (ROOT/(name+".m2")).write_text(text)
    CASES.append({
        "name":name,
        "timeout_seconds":timeout,
        "success_marker":"AUDIT_CASE_PASS "+name,
    })

def fresh_resolution_case(n, characteristic, length):
    field = FIELD_NAMES[characteristic]
    base = "QQ" if characteristic==0 else f"ZZ/{characteristic}"
    es,bs,toric,monomial = presentation(n)
    name = f"tables_n{n}_{field}_L{length}"

    code = f"""
aqField=({base});
aqP=aqField[
    {','.join(['a']+es+bs+['c'])},
    Degrees=>{m2list([1]*(n+1)+[n-2]*(n+1))}
];
aqI=ideal({','.join(toric)});
assert(dim(aqP/aqI)=={n+1});
aqCP=res(aqI,LengthLimit=>{length});
aqS=aqField[
    {','.join(es+bs)},
    Degrees=>{m2list([1]*n+[n-2]*n)}
];
aqM=ideal({','.join(monomial)});
assert(dim(aqS/aqM)=={n-1});
aqCS=res(aqM,LengthLimit=>{length});
print("ACTUAL_FIELD {name}");
print(aqField);
"""

    for k in range(length+1):
        expected = []
        for degree,count in beta(n,k).items():
            expected += [[degree]]*count
        code += f"""
aqExpected={m2list(expected)};
assert(sort(degrees(aqCP_{k}))==sort aqExpected);
assert(sort(degrees(aqCS_{k}))==sort aqExpected);
print("TORIC_DEGREES n={n} field={field} stage={k}");
print(tally(degrees(aqCP_{k})));
print("MONOMIAL_DEGREES n={n} field={field} stage={k}");
print(tally(degrees(aqCS_{k})));
"""
        if k >= 1:
            code += f"""
assert(isHomogeneous(aqCP.dd_{k}));
assert(isHomogeneous(aqCS.dd_{k}));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_{k}),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_{k}),
    aqEntry->aqZeroS(aqEntry)==0
));
"""
        if k >= 2:
            code += f"""
assert(aqCP.dd_{k-1}*aqCP.dd_{k}==0);
assert(aqCS.dd_{k-1}*aqCS.dd_{k}==0);
"""

    code += f"""
print("AUDIT_CASE_PASS {name}");
exit 0;
"""
    add_case(name,code,3500 if n>=7 else 1800)

def replay_explicit_case(field):
    base = "QQ" if field=="QQ" else "ZZ/2"
    name = "explicit_n6_"+field

    original_ledger = json.loads(
        (ROOT/"original/candidate-column-ledger.json").read_text()
    )
    candidate_ledger = json.loads(
        (ROOT/"explicit/candidate-formula-ledger.json").read_text()
    )
    labels = [
        x["label"] for x in original_ledger["candidate_order"]
    ]
    metadata = candidate_ledger["columns"]
    need(len(labels)==105 and len(metadata)==189,
         "Archived ledger dimensions failed")
    pos = {label:i for i,label in enumerate(labels)}
    vars_ = (
        ["a"]+[f"e{i}" for i in range(1,7)]
        +[f"b{i}" for i in range(1,7)]+["c"]
    )
    pairs = [
        [
            pos[item["marker_coordinate"]],
            vars_.index(item["marker_variable"]),
        ]
        for item in metadata
    ]
    expected = [[item["degree"]] for item in metadata]
    need(Counter(x[0] for x in expected)=={10:24,13:120,16:45},
         "Archived candidate degree ledger failed")

    code = f"""
aqField=({base});
aqRing=aqField[
    {','.join(vars_)},
    Degrees=>{{1,1,1,1,1,1,1,4,4,4,4,4,4,4}}
];
aqRead=(aqName,aqTarget)->(
    load aqName;
    aqResult:=map(aqTarget,,matrixEntries);
    assert(degrees target aqResult==targetDegrees);
    assert(degrees source aqResult==sourceDegrees);
    aqResult
);
aqD1=aqRead("original/D1_n6_{field}_data.m2",aqRing^1);
aqD2=aqRead("original/D2_n6_{field}_data.m2",source aqD1);
aqArchived=aqRead(
    "original/D3_minimal_n6_{field}_data.m2",source aqD2
);
aqSchreyer=aqRead(
    "original/D3_schreyer_n6_{field}_data.m2",source aqD2
);
aqCandidate=aqRead(
    "explicit/D3_candidate_{field}_data.m2",source aqD2
);
aqA=aqRead(
    "explicit/archived_from_candidate_{field}_data.m2",
    source aqCandidate
);
aqB=aqRead(
    "explicit/candidate_from_archived_{field}_data.m2",
    source aqArchived
);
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
assert(aqCandidate*aqA==aqArchived);
assert(aqArchived*aqB==aqCandidate);
assert(degrees source aqCandidate=={m2list(expected)});
assert(numColumns(mingens(image aqD2))==105);

aqVariables=flatten entries vars aqRing;
aqAtZero=map(
    aqField,aqRing,
    apply(aqVariables,aqVariable->0_aqField)
);
aqPairs={m2list(pairs)};
aqMarkerMatrix=matrix(
    aqField,
    apply(aqPairs,aqPair->apply(
        toList(0..188),
        aqColumn->aqAtZero(diff(
            aqVariables#(aqPair#1),
            aqCandidate_(aqPair#0,aqColumn)
        ))
    ))
);
assert(rank aqMarkerMatrix==189);
"""
    for q in (1,2,3):
        block = [
            j for j,item in enumerate(metadata)
            if item["family"]==f"Q{q}"
        ]
        need(len(block)==15,"Archived Q family size failed")
        code += f"""
aqQ=aqRead("explicit/Q{q}_{field}_data.m2",source aqD2);
assert(numColumns aqQ==15);
assert(all(degrees source aqQ,aqDegree->aqDegree=={{16}}));
assert(aqQ==submatrix(aqCandidate,,{m2list(block)}));
assert(aqD2*aqQ==0);
"""

    code += f"""
aqK1=ker aqD1;
assert(isSubset(image aqD2,aqK1));
assert(isSubset(aqK1,image aqD2));
aqK2=ker aqD2;
assert(isSubset(image aqCandidate,aqK2));
assert(isSubset(aqK2,image aqCandidate));
aqMinimal=mingens aqK2;
assert(numColumns aqMinimal==189);
assert(
    sort(degrees source aqMinimal)
    ==sort({m2list(expected)})
);
print("REPLAY_CANDIDATE_DEGREES {field}");
print(tally(degrees source aqMinimal));
print("AUDIT_CASE_PASS {name}");
exit 0;
"""
    add_case(name,code,1800)

print("PHASE 1: EXACT PYTHON TOPOLOGY",flush=True)
topology = run_topology()
identities = check_formula_identities()
print("FORMULA_IDENTITIES_PASS "+json.dumps(identities),flush=True)

save_json("PYTHON-REPORT.json",{
    "status":"PASS",
    "topology":topology,
    "formula_identities":identities,
    "scope":"Finite computations only",
})

print("PHASE 2: VERIFY AND SNAPSHOT RECEIPTS",flush=True)
provenance = {
    "original":snapshot(os.environ["AQ_ORIGINAL"],"original"),
    "explicit":snapshot(os.environ["AQ_EXPLICIT"],"explicit"),
}
save_json("INPUT-PROVENANCE.json",provenance)

required_original = [
    "candidate-column-ledger.json"
]+[
    f"{stem}_n6_{field}_data.m2"
    for field in ("QQ","F2")
    for stem in ("D1","D2","D3_minimal","D3_schreyer")
]
required_explicit = ["candidate-formula-ledger.json"]+[
    filename
    for field in ("QQ","F2")
    for filename in (
        f"D3_candidate_{field}_data.m2",
        f"archived_from_candidate_{field}_data.m2",
        f"candidate_from_archived_{field}_data.m2",
        f"Q1_{field}_data.m2",
        f"Q2_{field}_data.m2",
        f"Q3_{field}_data.m2",
    )
]
for name in required_original:
    need(name in provenance["original"]["files"],
         "Original required file not hashed: "+name)
for name in required_explicit:
    need(name in provenance["explicit"]["files"],
         "Explicit required file not hashed: "+name)

for field in ("QQ","F2"):
    replay_explicit_case(field)

for n in range(3,7):
    for characteristic in FIELDS:
        fresh_resolution_case(n,characteristic,n+1)

for n in (7,8):
    fresh_resolution_case(n,32003,4)

save_json("CASES.json",CASES)
print("CHECKER_GENERATION_PASS cases="+str(len(CASES)),flush=True)
