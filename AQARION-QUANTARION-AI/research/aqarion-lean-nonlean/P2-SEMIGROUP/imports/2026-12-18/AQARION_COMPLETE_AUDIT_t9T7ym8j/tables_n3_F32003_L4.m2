
aqField=(ZZ/32003);
aqP=aqField[
    a,e1,e2,e3,b1,b2,b3,c,
    Degrees=>{1,1,1,1,1,1,1,1}
];
aqI=ideal(a*b1-(e2*e3),a*b2-(e1*e3),a*b3-(e1*e2),e1*b1-a*c,e2*b2-a*c,e3*b3-a*c,b1*b2-c*(e3),b1*b3-c*(e2),b2*b3-c*(e1));
assert(dim(aqP/aqI)==4);
aqCP=res(aqI,LengthLimit=>4);
aqS=aqField[
    e1,e2,e3,b1,b2,b3,
    Degrees=>{1,1,1,1,1,1}
];
aqM=ideal(e2*e3,e1*e3,e1*e2,e1*b1,e2*b2,e3*b3,b1*b2,b1*b3,b2*b3);
assert(dim(aqS/aqM)==2);
aqCS=res(aqM,LengthLimit=>4);
print("ACTUAL_FIELD tables_n3_F32003_L4");
print(aqField);

aqExpected={{0}};
assert(sort(degrees(aqCP_0))==sort aqExpected);
assert(sort(degrees(aqCS_0))==sort aqExpected);
print("TORIC_DEGREES n=3 field=F32003 stage=0");
print(tally(degrees(aqCP_0)));
print("MONOMIAL_DEGREES n=3 field=F32003 stage=0");
print(tally(degrees(aqCS_0)));

aqExpected={{2},{2},{2},{2},{2},{2},{2},{2},{2}};
assert(sort(degrees(aqCP_1))==sort aqExpected);
assert(sort(degrees(aqCS_1))==sort aqExpected);
print("TORIC_DEGREES n=3 field=F32003 stage=1");
print(tally(degrees(aqCP_1)));
print("MONOMIAL_DEGREES n=3 field=F32003 stage=1");
print(tally(degrees(aqCS_1)));

assert(isHomogeneous(aqCP.dd_1));
assert(isHomogeneous(aqCS.dd_1));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_1),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_1),
    aqEntry->aqZeroS(aqEntry)==0
));

aqExpected={{3},{3},{3},{3},{3},{3},{3},{3},{3},{3},{3},{3},{3},{3},{3},{3}};
assert(sort(degrees(aqCP_2))==sort aqExpected);
assert(sort(degrees(aqCS_2))==sort aqExpected);
print("TORIC_DEGREES n=3 field=F32003 stage=2");
print(tally(degrees(aqCP_2)));
print("MONOMIAL_DEGREES n=3 field=F32003 stage=2");
print(tally(degrees(aqCS_2)));

assert(isHomogeneous(aqCP.dd_2));
assert(isHomogeneous(aqCS.dd_2));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_2),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_2),
    aqEntry->aqZeroS(aqEntry)==0
));

assert(aqCP.dd_1*aqCP.dd_2==0);
assert(aqCS.dd_1*aqCS.dd_2==0);

aqExpected={{4},{4},{4},{4},{4},{4},{4},{4},{4}};
assert(sort(degrees(aqCP_3))==sort aqExpected);
assert(sort(degrees(aqCS_3))==sort aqExpected);
print("TORIC_DEGREES n=3 field=F32003 stage=3");
print(tally(degrees(aqCP_3)));
print("MONOMIAL_DEGREES n=3 field=F32003 stage=3");
print(tally(degrees(aqCS_3)));

assert(isHomogeneous(aqCP.dd_3));
assert(isHomogeneous(aqCS.dd_3));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_3),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_3),
    aqEntry->aqZeroS(aqEntry)==0
));

assert(aqCP.dd_2*aqCP.dd_3==0);
assert(aqCS.dd_2*aqCS.dd_3==0);

aqExpected={{6}};
assert(sort(degrees(aqCP_4))==sort aqExpected);
assert(sort(degrees(aqCS_4))==sort aqExpected);
print("TORIC_DEGREES n=3 field=F32003 stage=4");
print(tally(degrees(aqCP_4)));
print("MONOMIAL_DEGREES n=3 field=F32003 stage=4");
print(tally(degrees(aqCS_4)));

assert(isHomogeneous(aqCP.dd_4));
assert(isHomogeneous(aqCS.dd_4));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_4),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_4),
    aqEntry->aqZeroS(aqEntry)==0
));

assert(aqCP.dd_3*aqCP.dd_4==0);
assert(aqCS.dd_3*aqCS.dd_4==0);

print("AUDIT_CASE_PASS tables_n3_F32003_L4");
exit 0;
