import hashlib
import json
import math
import os
import re
from pathlib import Path

source = Path(os.environ["AQ_FAMILY_SOURCE"])
work = Path(os.environ["AQ_FAMILY_WORK"])
original_bytes = source.read_bytes()
original = original_bytes.decode()

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def m2list(values):
    return "{" + ",".join(
        "{" + str(value) + "}" for value in values
    ) + "}"

n_pattern = re.compile(
    r"^[ \t]*n[ \t]*=[ \t]*[^;\r\n]+;?[ \t]*$",
    re.MULTILINE,
)
betti_pattern = re.compile(
    r"\bbetti[ \t]+res[ \t]+I\b"
)

need(
    len(n_pattern.findall(original)) == 1,
    "STOP: expected exactly one standalone n assignment.",
)
need(
    len(betti_pattern.findall(original)) == 1,
    "STOP: expected exactly one 'betti res I' expression. "
    "No guess or broad replacement was made.",
)

(work / "fam_6_original.m2").write_bytes(original_bytes)

predictions = {}

for n in (7, 8):
    text, count = n_pattern.subn(f"n={n};", original)
    need(count == 1, "n replacement failed")

    text, count = betti_pattern.subn(
        "(aqFamilyResolution = res(I, LengthLimit => 3); "
        "betti aqFamilyResolution)",
        text,
    )
    need(count == 1, "Resolution replacement failed")

    expected1 = (
        [n-1] * (2*n)
        + [2*n-4] * math.comb(n, 2)
    )
    expected2 = (
        [n] * (n-1)
        + [2*n-3] * (2*n*(n-1))
        + [3*n-6] * (2*math.comb(n, 3))
    )
    expected3 = (
        [2*n-2] * (n*(n-2))
        + [3*n-5] * (6*math.comb(n, 3))
        + [4*n-8] * (3*math.comb(n, 4))
    )

    predictions[n] = {
        "third_total": len(expected3),
        "third_degrees": {
            str(2*n-2): n*(n-2),
            str(3*n-5): 6*math.comb(n, 3),
            str(4*n-8): 3*math.comb(n, 4),
        },
    }

    text += "\n\n"
    text += f'''
print("FAMILY3_RESULT_START n={n}");
print("COEFFICIENT_RING");
print(coefficientRing ring I);
print("CHARACTERISTIC");
print(char ring I);
print("BETTI_TABLE_REQUESTED_THROUGH_COLUMN_3");
print(betti aqFamilyResolution);

aqActual1=degrees(aqFamilyResolution_1);
aqActual2=degrees(aqFamilyResolution_2);
aqActual3=degrees(aqFamilyResolution_3);

assert(isHomogeneous(aqFamilyResolution.dd_1));
assert(isHomogeneous(aqFamilyResolution.dd_2));
assert(isHomogeneous(aqFamilyResolution.dd_3));
assert(aqFamilyResolution.dd_1*aqFamilyResolution.dd_2==0);
assert(aqFamilyResolution.dd_2*aqFamilyResolution.dd_3==0);

print("ACTUAL_COLUMN_1_DEGREES n={n}");
print(tally aqActual1);
print("ACTUAL_COLUMN_2_DEGREES n={n}");
print(tally aqActual2);
print("ACTUAL_COLUMN_3_DEGREES n={n}");
print(tally aqActual3);

aqExpected1={m2list(expected1)};
aqExpected2={m2list(expected2)};
aqExpected3={m2list(expected3)};

aqMatch1=(sort aqActual1==sort aqExpected1);
aqMatch2=(sort aqActual2==sort aqExpected2);
aqMatch3=(sort aqActual3==sort aqExpected3);

print("COLUMN_1_PREDICTION_MATCH n={n}: "|toString aqMatch1);
print("COLUMN_2_PREDICTION_MATCH n={n}: "|toString aqMatch2);
print("COLUMN_3_PREDICTION_MATCH n={n}: "|toString aqMatch3);

aqHandle=openOut "actual_degrees_n{n}.m2";
aqHandle << "column1Degrees = "
    << toExternalString(aqActual1) << ";" << endl;
aqHandle << "column2Degrees = "
    << toExternalString(aqActual2) << ";" << endl;
aqHandle << "column3Degrees = "
    << toExternalString(aqActual3) << ";" << endl;
close aqHandle;

if aqMatch3 then (
    print("BETA3_CONJECTURE_MATCH n={n}");
) else (
    print("BETA3_CONJECTURE_MISMATCH n={n}");
);

print("FAMILY3_COMPUTATION_COMPLETED n={n}");
exit 0;
'''
    (work / f"fam3_{n}.m2").write_text(text)

(work / "INPUT-PROVENANCE.json").write_text(
    json.dumps({
        "source": str(source),
        "source_sha256": sha(original_bytes),
        "coefficient_field": "Preserved from original fam_6.m2",
        "predictions": predictions,
        "governance": "FROZEN / EXACT / NO PROMOTION",
    }, indent=2) + "\n"
)

print("SOURCE_READ=PASS")
print("EXACT_N_AND_RESOLUTION_REPLACEMENTS=PASS")
print(json.dumps(predictions, indent=2))
