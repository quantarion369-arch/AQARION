
aqField=(ZZ/32003);
aqP=aqField[
    a,e1,e2,e3,e4,e5,e6,b1,b2,b3,b4,b5,b6,c,
    Degrees=>{1,1,1,1,1,1,1,4,4,4,4,4,4,4}
];
aqI=ideal(a*b1-(e2*e3*e4*e5*e6),a*b2-(e1*e3*e4*e5*e6),a*b3-(e1*e2*e4*e5*e6),a*b4-(e1*e2*e3*e5*e6),a*b5-(e1*e2*e3*e4*e6),a*b6-(e1*e2*e3*e4*e5),e1*b1-a*c,e2*b2-a*c,e3*b3-a*c,e4*b4-a*c,e5*b5-a*c,e6*b6-a*c,b1*b2-c*(e3*e4*e5*e6),b1*b3-c*(e2*e4*e5*e6),b1*b4-c*(e2*e3*e5*e6),b1*b5-c*(e2*e3*e4*e6),b1*b6-c*(e2*e3*e4*e5),b2*b3-c*(e1*e4*e5*e6),b2*b4-c*(e1*e3*e5*e6),b2*b5-c*(e1*e3*e4*e6),b2*b6-c*(e1*e3*e4*e5),b3*b4-c*(e1*e2*e5*e6),b3*b5-c*(e1*e2*e4*e6),b3*b6-c*(e1*e2*e4*e5),b4*b5-c*(e1*e2*e3*e6),b4*b6-c*(e1*e2*e3*e5),b5*b6-c*(e1*e2*e3*e4));
assert(dim(aqP/aqI)==7);
aqCP=res(aqI,LengthLimit=>7);
aqS=aqField[
    e1,e2,e3,e4,e5,e6,b1,b2,b3,b4,b5,b6,
    Degrees=>{1,1,1,1,1,1,4,4,4,4,4,4}
];
aqM=ideal(e2*e3*e4*e5*e6,e1*e3*e4*e5*e6,e1*e2*e4*e5*e6,e1*e2*e3*e5*e6,e1*e2*e3*e4*e6,e1*e2*e3*e4*e5,e1*b1,e2*b2,e3*b3,e4*b4,e5*b5,e6*b6,b1*b2,b1*b3,b1*b4,b1*b5,b1*b6,b2*b3,b2*b4,b2*b5,b2*b6,b3*b4,b3*b5,b3*b6,b4*b5,b4*b6,b5*b6);
assert(dim(aqS/aqM)==5);
aqCS=res(aqM,LengthLimit=>7);
print("ACTUAL_FIELD tables_n6_F32003_L7");
print(aqField);

aqExpected={{0}};
assert(sort(degrees(aqCP_0))==sort aqExpected);
assert(sort(degrees(aqCS_0))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=0");
print(tally(degrees(aqCP_0)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=0");
print(tally(degrees(aqCS_0)));

aqExpected={{5},{5},{5},{5},{5},{5},{5},{5},{5},{5},{5},{5},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8},{8}};
assert(sort(degrees(aqCP_1))==sort aqExpected);
assert(sort(degrees(aqCS_1))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=1");
print(tally(degrees(aqCP_1)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=1");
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

aqExpected={{6},{6},{6},{6},{6},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{9},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12},{12}};
assert(sort(degrees(aqCP_2))==sort aqExpected);
assert(sort(degrees(aqCS_2))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=2");
print(tally(degrees(aqCP_2)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=2");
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

aqExpected={{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{10},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{13},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16},{16}};
assert(sort(degrees(aqCP_3))==sort aqExpected);
assert(sort(degrees(aqCS_3))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=3");
print(tally(degrees(aqCP_3)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=3");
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

aqExpected={{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{14},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{17},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20},{20}};
assert(sort(degrees(aqCP_4))==sort aqExpected);
assert(sort(degrees(aqCS_4))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=4");
print(tally(degrees(aqCP_4)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=4");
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

aqExpected={{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{18},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{21},{24},{24},{24},{24},{24}};
assert(sort(degrees(aqCP_5))==sort aqExpected);
assert(sort(degrees(aqCS_5))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=5");
print(tally(degrees(aqCP_5)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=5");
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

aqExpected={{22},{22},{22},{22},{22},{22},{22},{22},{22},{22},{22},{22},{22},{22},{22},{25},{25},{25},{25},{25},{25},{25},{25},{25},{25},{25},{25}};
assert(sort(degrees(aqCP_6))==sort aqExpected);
assert(sort(degrees(aqCS_6))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=6");
print(tally(degrees(aqCP_6)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=6");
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

aqExpected={{30}};
assert(sort(degrees(aqCP_7))==sort aqExpected);
assert(sort(degrees(aqCS_7))==sort aqExpected);
print("TORIC_DEGREES n=6 field=F32003 stage=7");
print(tally(degrees(aqCP_7)));
print("MONOMIAL_DEGREES n=6 field=F32003 stage=7");
print(tally(degrees(aqCS_7)));

assert(isHomogeneous(aqCP.dd_7));
assert(isHomogeneous(aqCS.dd_7));
aqZeroP=map(
    aqField,aqP,
    apply(flatten entries vars aqP,aqVariable->0_aqField)
);
aqZeroS=map(
    aqField,aqS,
    apply(flatten entries vars aqS,aqVariable->0_aqField)
);
assert(all(
    flatten entries(aqCP.dd_7),
    aqEntry->aqZeroP(aqEntry)==0
));
assert(all(
    flatten entries(aqCS.dd_7),
    aqEntry->aqZeroS(aqEntry)==0
));

assert(aqCP.dd_6*aqCP.dd_7==0);
assert(aqCS.dd_6*aqCS.dd_7==0);

print("AUDIT_CASE_PASS tables_n6_F32003_L7");
exit 0;
