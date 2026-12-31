n=7;
R = ZZ/32003[a, e_1..e_n, b_1..b_n, c, Degrees => {1} | toList(n:1) | toList(n:n-2) | {n-2}];
f = apply(toList(1..n), i -> a*b_i - product(select(toList(1..n), j -> j != i), j -> e_j));
g = apply(toList(1..n), i -> e_i*b_i - a*c);
h = flatten apply(toList(1..n), i -> apply(select(toList(1..n), j -> j > i), j -> b_i*b_j - c*product(select(toList(1..n), k -> k != i and k != j), k -> e_k)));
I = ideal(f|g|h);
print("n = " | toString n | "  dim R/I = " | toString dim(R/I) | "  expected " | toString(n+1));
print (aqFamilyResolution = res(I, LengthLimit => 3); betti aqFamilyResolution);



print("FAMILY3_RESULT_START n=7");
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

print("ACTUAL_COLUMN_1_DEGREES n=7");
print(tally aqActual1);
print("ACTUAL_COLUMN_2_DEGREES n=7");
print(tally aqActual2);
print("ACTUAL_COLUMN_3_DEGREES n=7");
print(tally aqActual3);

aqExpected1={{6},{6},{6},{6},{6},{6},{6},{6},{6},{6},{6},{6},{6},{6},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10}};
aqExpected2={{7},{7},{7},{7},{7},{7},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15},{15}};
aqExpected3={{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20}};

aqMatch1=(sort aqActual1==sort aqExpected1);
aqMatch2=(sort aqActual2==sort aqExpected2);
aqMatch3=(sort aqActual3==sort aqExpected3);

print("COLUMN_1_PREDICTION_MATCH n=7: "|toString aqMatch1);
print("COLUMN_2_PREDICTION_MATCH n=7: "|toString aqMatch2);
print("COLUMN_3_PREDICTION_MATCH n=7: "|toString aqMatch3);

aqHandle=openOut "actual_degrees_n7.m2";
aqHandle << "column1Degrees = " << toExternalString(aqActual1) << ";" << endl;
aqHandle << "column2Degrees = " << toExternalString(aqActual2) << ";" << endl;
aqHandle << "column3Degrees = " << toExternalString(aqActual3) << ";" << endl;
close aqHandle;
load "actual_degrees_n7.m2";
assert(column1Degrees == aqActual1);
assert(column2Degrees == aqActual2);
assert(column3Degrees == aqActual3);
print("SERIALIZATION_ROUNDTRIP_OK n=7");

if aqMatch3 then (
    print("BETA3_CONJECTURE_MATCH n=7");
) else (
    print("BETA3_CONJECTURE_MISMATCH n=7");
);

print("FAMILY3_COMPUTATION_COMPLETED n=7");
exit 0;
