
aqField=(ZZ/32003);
aqP=aqField[
    a,e1,e2,e3,e4,e5,b1,b2,b3,b4,b5,c,
    Degrees=>{1,1,1,1,1,1,3,3,3,3,3,3}
];
aqI=ideal(a*b1-(e2*e3*e4*e5),a*b2-(e1*e3*e4*e5),a*b3-(e1*e2*e4*e5),a*b4-(e1*e2*e3*e5),a*b5-(e1*e2*e3*e4),e1*b1-a*c,e2*b2-a*c,e3*b3-a*c,e4*b4-a*c,e5*b5-a*c,b1*b2-c*(e3*e4*e5),b1*b3-c*(e2*e4*e5),b1*b4-c*(e2*e3*e5),b1*b5-c*(e2*e3*e4),b2*b3-c*(e1*e4*e5),b2*b4-c*(e1*e3*e5),b2*b5-c*(e1*e3*e4),b3*b4-c*(e1*e2*e5),b3*b5-c*(e1*e2*e4),b4*b5-c*(e1*e2*e3));
assert(dim(aqP/aqI)==6);
aqCP=res(aqI,LengthLimit=>6);
aqS=aqField[
    e1,e2,e3,e4,e5,b1,b2,b3,b4,b5,
    Degrees=>{1,1,1,1,1,3,3,3,3,3}
];
aqM=ideal(e2*e3*e4*e5,e1*e3*e4*e5,e1*e2*e4*e5,e1*e2*e3*e5,e1*e2*e3*e4,e1*b1,e2*b2,e3*b3,e4*b4,e5*b5,b1*b2,b1*b3,b1*b4,b1*b5,b2*b3,b2*b4,b2*b5,b3*b4,b3*b5,b4*b5);
assert(dim(aqS/aqM)==4);
aqCS=res(aqM,LengthLimit=>6);
print("ACTUAL_FIELD tables_n5_F32003_L6");
print(aqField);

aqExpected={{0}};
assert(sort(degrees(aqCP_0))==sort aqExpected);
assert(sort(degrees(aqCS_0))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=0");
print(tally(degrees(aqCP_0)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=0");
print(tally(degrees(aqCS_0)));

aqExpected={{4},{4},{4},{4},{4},{4},{4},{4},{4},{4},{6},{6},{6},{6},{6},{6},{6},{6},{6},{6}};
assert(sort(degrees(aqCP_1))==sort aqExpected);
assert(sort(degrees(aqCS_1))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=1");
print(tally(degrees(aqCP_1)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=1");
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

aqExpected={{5},{5},{5},{5},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{7},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9}};
assert(sort(degrees(aqCP_2))==sort aqExpected);
assert(sort(degrees(aqCS_2))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=2");
print(tally(degrees(aqCP_2)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=2");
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

aqExpected={{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12}};
assert(sort(degrees(aqCP_3))==sort aqExpected);
assert(sort(degrees(aqCS_3))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=3");
print(tally(degrees(aqCP_3)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=3");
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

aqExpected={{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{11},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{15},{15},{15},{15}};
assert(sort(degrees(aqCP_4))==sort aqExpected);
assert(sort(degrees(aqCS_4))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=4");
print(tally(degrees(aqCP_4)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=4");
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

aqExpected={{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16}};
assert(sort(degrees(aqCP_5))==sort aqExpected);
assert(sort(degrees(aqCS_5))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=5");
print(tally(degrees(aqCP_5)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=5");
print(tally(degrees(aqCS_5)));

assert(isHomogeneous(aqCP.dd_5));
assert(isHomogeneous(aqCS.dd_5));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_5),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_5),
    aqEntry->aqZeroS(aqEntry)==0
));

assert(aqCP.dd_4*aqCP.dd_5==0);
assert(aqCS.dd_4*aqCS.dd_5==0);

aqExpected={{20}};
assert(sort(degrees(aqCP_6))==sort aqExpected);
assert(sort(degrees(aqCS_6))==sort aqExpected);
print("TORIC_DEGREES n=5 field=F32003 stage=6");
print(tally(degrees(aqCP_6)));
print("MONOMIAL_DEGREES n=5 field=F32003 stage=6");
print(tally(degrees(aqCS_6)));

assert(isHomogeneous(aqCP.dd_6));
assert(isHomogeneous(aqCS.dd_6));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_6),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_6),
    aqEntry->aqZeroS(aqEntry)==0
));

assert(aqCP.dd_5*aqCP.dd_6==0);
assert(aqCS.dd_5*aqCS.dd_6==0);

print("AUDIT_CASE_PASS tables_n5_F32003_L6");
exit 0;
