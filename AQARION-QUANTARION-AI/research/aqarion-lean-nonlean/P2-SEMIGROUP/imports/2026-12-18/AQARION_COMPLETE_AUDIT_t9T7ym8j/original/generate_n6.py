import itertools
import json
from pathlib import Path

n = 6
root = Path.cwd()

labels = (
    [f"f{i}" for i in range(1,n+1)]
    + [f"g{i}" for i in range(1,n+1)]
    + [
        f"h{i}_{j}"
        for i,j in itertools.combinations(range(1,n+1),2)
    ]
)
index = {label:i for i,label in enumerate(labels)}

def e(i):
    return f"e{i}"

def b(i):
    return f"b{i}"

def product_excluding(excluded):
    factors = [
        e(k) for k in range(1,n+1)
        if k not in excluded
    ]
    return "*".join(factors) if factors else "1"

def h(i,j):
    i,j = sorted((i,j))
    return index[f"h{i}_{j}"]

columns = []
column_labels = []
column_degrees = []

def add(label,degree,entries):
    column = {}
    for row,coefficient in entries:
        if row in column:
            raise RuntimeError(f"Repeated row in {label}")
        column[row] = coefficient
    columns.append(column)
    column_labels.append(label)
    column_degrees.append(degree)

for i in range(1,n):
    add(f"U_{i}",n,[
        (index[f"f{i}"],e(i)),
        (index[f"f{n}"],f"-{e(n)}"),
        (index[f"g{i}"],"-a"),
        (index[f"g{n}"],"a"),
    ])

for i in range(1,n+1):
    for j in range(1,n+1):
        if i == j:
            continue
        add(f"V_{i}_{j}",2*n-3,[
            (h(i,j),"a"),
            (index[f"f{j}"],f"-{b(i)}"),
            (index[f"g{i}"],f"-({product_excluding({i,j})})"),
        ])

for i in range(1,n+1):
    for j in range(1,n+1):
        if i == j:
            continue
        add(f"W_{i}_{j}",2*n-3,[
            (index[f"g{j}"],b(i)),
            (h(i,j),f"-{e(j)}"),
            (index[f"f{i}"],"c"),
        ])

for i,j,k in itertools.combinations(range(1,n+1),3):
    cp = f"c*({product_excluding({i,j,k})})"

    add(f"T1_{i}_{j}_{k}",3*n-6,[
        (h(i,j),b(k)),
        (h(j,k),f"-{b(i)}"),
        (index[f"g{k}"],cp),
        (index[f"g{i}"],f"-({cp})"),
    ])

    add(f"T2_{i}_{j}_{k}",3*n-6,[
        (h(i,k),b(j)),
        (h(j,k),f"-{b(i)}"),
        (index[f"g{j}"],cp),
        (index[f"g{i}"],f"-({cp})"),
    ])

if len(columns) != 105:
    raise RuntimeError("Candidate count is not 105")

defining = []
for i in range(1,n+1):
    defining.append(f"a*{b(i)}-({product_excluding({i})})")
for i in range(1,n+1):
    defining.append(f"{e(i)}*{b(i)}-a*c")
for i,j in itertools.combinations(range(1,n+1),2):
    defining.append(
        f"{b(i)}*{b(j)}-c*({product_excluding({i,j})})"
    )

rows = [
    "{" + ",".join(col.get(r,"0") for col in columns) + "}"
    for r in range(len(labels))
]
matrix_data = "{" + ",\n".join(rows) + "}"

variables = (
    ["a"]+[e(i) for i in range(1,n+1)]
    +[b(i) for i in range(1,n+1)]+["c"]
)
degrees = [1]*(n+1)+[n-2]*(n+1)
expected_degrees = (
    "{" + ",".join("{"+str(d)+"}" for d in column_degrees) + "}"
)

for field,coefficient_ring in (("QQ","QQ"),("F2","ZZ/2")):
    script = f'''
aqRing=({coefficient_ring})[
    {",".join(variables)},
    Degrees=>{{{",".join(map(str,degrees))}}}
];

aqD1=matrix{{{{{",".join(defining)}}}}};
aqD2=map(source aqD1,,{matrix_data});
aqExpectedDegrees={expected_degrees};

-- Export data as executable assignments over the stated ring.
aqSaveMatrix=(aqFilename,aqMatrixToSave)->(
    aqFileHandle:=openOut aqFilename;
    aqFileHandle << "matrixEntries = "
        << toExternalString(entries aqMatrixToSave) << ";" << endl;
    aqFileHandle << "targetDegrees = "
        << toExternalString(degrees target aqMatrixToSave)
        << ";" << endl;
    aqFileHandle << "sourceDegrees = "
        << toExternalString(degrees source aqMatrixToSave)
        << ";" << endl;
    close aqFileHandle;
);

aqSaveMatrix("D1_n6_{field}_data.m2",aqD1);
aqSaveMatrix("D2_n6_{field}_data.m2",aqD2);

print("STAGE_CANDIDATE_START n=6 field={field}");
assert(numColumns aqD1==27);
assert(numColumns aqD2==105);
assert(target aqD2==source aqD1);
assert(isHomogeneous aqD1);
assert(isHomogeneous aqD2);
assert(aqD1*aqD2==0);
print("CANDIDATE_IDENTITIES_PASS n=6 field={field}");

aqKernelD1=ker aqD1;
assert(isSubset(image aqD2,aqKernelD1));
assert(isSubset(aqKernelD1,image aqD2));
print("CANDIDATE_KERNEL_EQUALITY_PASS n=6 field={field}");

aqMinimalD1=mingens(image aqD1);
aqMinimalKernelD1=mingens aqKernelD1;
assert(numColumns aqMinimalD1==27);
assert(numColumns aqMinimalKernelD1==105);
assert(
    sort(degrees source aqMinimalKernelD1)
    ==sort(aqExpectedDegrees)
);
assert(
    sort(degrees source aqD2)
    ==sort(aqExpectedDegrees)
);

print("SECOND_BETTI_DEGREES n=6 field={field}");
print(tally(degrees source aqMinimalKernelD1));
print("N6_CANDIDATE_COMPLETENESS_MINIMALITY_PASS field={field}");

-- Next module: relations among the 105 candidate columns.
print("STAGE_NEXT_SYZYGY_START n=6 field={field}");

aqSchreyerInput=schreyerOrder aqD2;
aqRawD3=syz aqSchreyerInput;

-- Recast into the actual graded source of D2.
aqD3=map(source aqD2,,entries aqRawD3);
assert(target aqD3==source aqD2);
assert(isHomogeneous aqD3);
assert(aqD2*aqD3==0);

aqSaveMatrix("D3_schreyer_n6_{field}_data.m2",aqD3);

aqKernelD2=ker aqD2;
assert(isSubset(image aqD3,aqKernelD2));
assert(isSubset(aqKernelD2,image aqD3));
print("SCHREYER_NEXT_KERNEL_EQUALITY_PASS n=6 field={field}");

-- Replace the generally nonminimal Schreyer columns by minimal ones.
aqD3MinimalRaw=mingens aqKernelD2;
aqD3Minimal=map(source aqD2,,entries aqD3MinimalRaw);
assert(isHomogeneous aqD3Minimal);
assert(aqD2*aqD3Minimal==0);
assert(isSubset(image aqD3Minimal,aqKernelD2));
assert(isSubset(aqKernelD2,image aqD3Minimal));

aqSaveMatrix("D3_minimal_n6_{field}_data.m2",aqD3Minimal);

print("SCHREYER_D3_COLUMN_COUNT n=6 field={field}");
print(numColumns aqD3);
print("MINIMAL_D3_COLUMN_COUNT n=6 field={field}");
print(numColumns aqD3Minimal);
print("THIRD_BETTI_DEGREES n=6 field={field}");
print(tally(degrees source aqD3Minimal));

aqDegreeHandle=openOut "degree-ledger_n6_{field}.txt";
aqDegreeHandle << "D1 source degrees: "
    << toExternalString(degrees source aqD1) << endl;
aqDegreeHandle << "D2 source degrees: "
    << toExternalString(degrees source aqD2) << endl;
aqDegreeHandle << "D3 minimal source degrees: "
    << toExternalString(degrees source aqD3Minimal) << endl;
close aqDegreeHandle;

print("N6_NEXT_SYZYGY_EXACTNESS_PASS field={field}");
print("AQARION_N6_TWO_STAGE_AUDIT_PASS field={field}");
'''
    (root/f"check_n6_{field}.m2").write_text(
        script,encoding="utf-8"
    )
    print(f"GENERATED check_n6_{field}.m2 candidates=105")

(root/"candidate-column-ledger.json").write_text(
    json.dumps({
        "n":n,
        "defining_generator_order":labels,
        "candidate_order":[
            {"label":label,"degree":degree}
            for label,degree in zip(column_labels,column_degrees)
        ],
        "governance":"FROZEN / EXACT / NO PROMOTION",
    },indent=2)+"\n"
)
