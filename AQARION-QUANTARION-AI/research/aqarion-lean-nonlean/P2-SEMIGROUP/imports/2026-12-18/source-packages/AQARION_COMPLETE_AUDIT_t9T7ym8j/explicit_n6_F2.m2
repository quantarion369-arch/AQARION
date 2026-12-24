
aqField=(ZZ/2);
aqRing=aqField[
    a,e1,e2,e3,e4,e5,e6,b1,b2,b3,b4,b5,b6,c,
    Degrees=>{1,1,1,1,1,1,1,4,4,4,4,4,4,4}
];
aqRead=(aqName,aqTarget)->(
    load aqName;
    aqResult:=map(aqTarget,,matrixEntries);
    assert(degrees target aqResult==targetDegrees);
    assert(degrees source aqResult==sourceDegrees);
    aqResult
);
aqD1=aqRead("original/D1_n6_F2_data.m2",aqRing^1);
aqD2=aqRead("original/D2_n6_F2_data.m2",source aqD1);
aqArchived=aqRead(
    "original/D3_minimal_n6_F2_data.m2",source aqD2
);
aqSchreyer=aqRead(
    "original/D3_schreyer_n6_F2_data.m2",source aqD2
);
aqCandidate=aqRead(
    "explicit/D3_candidate_F2_data.m2",source aqD2
);
aqA=aqRead(
    "explicit/archived_from_candidate_F2_data.m2",
    source aqCandidate
);
aqB=aqRead(
    "explicit/candidate_from_archived_F2_data.m2",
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
assert(degrees source aqCandidate=={{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16}});
assert(numColumns(mingens(image aqD2))==105);

aqVariables=flatten entries vars aqRing;
aqAtZero=map(
    aqField,aqRing,
    apply(aqVariables,aqVariable->0_aqField)
);
aqPairs={{5,2},{6,3},{7,4},{8,5},{10,1},{11,3},{12,4},{13,5},{15,1},{16,2},{17,4},{18,5},{20,1},{21,2},{22,3},{23,5},{25,1},{26,2},{27,3},{28,4},{30,1},{31,2},{32,3},{33,4},{65,0},{66,0},{65,2},{66,3},{65,1},{5,9},{67,0},{68,0},{67,2},{68,4},{67,1},{5,10},{69,0},{70,0},{69,2},{70,5},{69,1},{5,11},{71,0},{72,0},{71,2},{72,6},{71,1},{5,12},{73,0},{74,0},{73,3},{74,4},{73,1},{6,10},{75,0},{76,0},{75,3},{76,5},{75,1},{6,11},{77,0},{78,0},{77,3},{78,6},{77,1},{6,12},{79,0},{80,0},{79,4},{80,5},{79,1},{7,11},{81,0},{82,0},{81,4},{82,6},{81,1},{7,12},{83,0},{84,0},{83,5},{84,6},{83,1},{8,12},{85,0},{86,0},{85,3},{86,4},{85,2},{11,10},{87,0},{88,0},{87,3},{88,5},{87,2},{11,11},{89,0},{90,0},{89,3},{90,6},{89,2},{11,12},{91,0},{92,0},{91,4},{92,5},{91,2},{12,11},{93,0},{94,0},{93,4},{94,6},{93,2},{12,12},{95,0},{96,0},{95,5},{96,6},{95,2},{13,12},{97,0},{98,0},{97,4},{98,5},{97,3},{17,11},{99,0},{100,0},{99,4},{100,6},{99,3},{17,12},{101,0},{102,0},{101,5},{102,6},{101,3},{18,12},{103,0},{104,0},{103,5},{104,6},{103,4},{23,12},{65,10},{66,10},{68,9},{65,11},{66,11},{70,9},{65,12},{66,12},{72,9},{67,11},{68,11},{70,10},{67,12},{68,12},{72,10},{69,12},{70,12},{72,11},{73,11},{74,11},{76,10},{73,12},{74,12},{78,10},{75,12},{76,12},{78,11},{79,12},{80,12},{82,11},{85,11},{86,11},{88,10},{85,12},{86,12},{90,10},{87,12},{88,12},{90,11},{91,12},{92,12},{94,11},{97,12},{98,12},{100,11}};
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

aqQ=aqRead("explicit/Q1_F2_data.m2",source aqD2);
assert(numColumns aqQ==15);
assert(all(degrees source aqQ,aqDegree->aqDegree=={16}));
assert(aqQ==submatrix(aqCandidate,,{144,147,150,153,156,159,162,165,168,171,174,177,180,183,186}));
assert(aqD2*aqQ==0);

aqQ=aqRead("explicit/Q2_F2_data.m2",source aqD2);
assert(numColumns aqQ==15);
assert(all(degrees source aqQ,aqDegree->aqDegree=={16}));
assert(aqQ==submatrix(aqCandidate,,{145,148,151,154,157,160,163,166,169,172,175,178,181,184,187}));
assert(aqD2*aqQ==0);

aqQ=aqRead("explicit/Q3_F2_data.m2",source aqD2);
assert(numColumns aqQ==15);
assert(all(degrees source aqQ,aqDegree->aqDegree=={16}));
assert(aqQ==submatrix(aqCandidate,,{146,149,152,155,158,161,164,167,170,173,176,179,182,185,188}));
assert(aqD2*aqQ==0);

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
    ==sort({{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16}})
);
print("REPLAY_CANDIDATE_DEGREES F2");
print(tally(degrees source aqMinimal));
print("AUDIT_CASE_PASS explicit_n6_F2");
exit 0;
