-- Exact archived matrices: no recomputed resolution substituted.
-- Archive SHA256: 1a9f22866a38f135859a41616f18a5756e7fdecc921a2f36b078c20db334a8a0
-- Matrix convention: rows=target, columns=source.
-- Basis order is exactly the order in the JSON archive.

R = ZZ[A,E0,E1,E2,E3,B0,B1,B2,B3,C, Degrees => {1,1,1,1,1,2,2,2,2,2}];
assert(coefficientRing R === ZZ);
print "COEFFICIENT_RING_ZZ: PASS";

F0 = R^{0};
F1 = R^{-3,-3,-3,-3,-3,-3,-3,-3,-4,-4,-4,-4,-4,-4};
F2 = R^{-4,-4,-4,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-5,-6,-6,-6,-6,-6,-6,-6,-6};
F3 = R^{-6,-6,-6,-6,-6,-6,-6,-6,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-7,-8,-8,-8};
F4 = R^{-8,-8,-8,-8,-8,-8,-9,-9,-9,-9,-9,-9,-9,-9};
F5 = R^{-12};

D1 = map(F0, F1, matrix {
{(((-A)*C)+(B0*E0)), (((-B0)*E0)+(B3*E3)), (((-B1)*E1)+(B3*E3)), (((-B2)*E2)+(B3*E3)), ((A*B3)-((E0*E1)*E2)), (((-A)*B2)+((E0*E1)*E3)), ((A*B1)-((E0*E2)*E3)), (((-A)*B0)+((E1*E2)*E3)), (((-B2)*B3)+((C*E0)*E1)), (((-B1)*B3)+((C*E0)*E2)), ((B1*B2)-((C*E0)*E3)), (((-B0)*B3)+((C*E1)*E2)), ((B0*B2)-((C*E1)*E3)), (((-B0)*B1)+((C*E2)*E3))}
});
assert(isHomogeneous D1);


assert(coefficientRing R === ZZ);
assert(numRows D1 == 1);
assert(numColumns D1 == 14);
print "ARCHIVED_D1_OVER_ZZ: PASS";

I = ideal D1;

U = ZZ[x0,x1,x2,x3,s];
assert(coefficientRing U === ZZ);

phi = map(U,R,{
    s,
    x0*s,
    x1*s,
    x2*s,
    x3*s,
    x1*x2*x3*s^2,
    x0*x2*x3*s^2,
    x0*x1*x3*s^2,
    x0*x1*x2*s^2,
    x0*x1*x2*x3*s^2
});

print "Checking archived generators under monomial map";
assert(phi(I) == 0);
print "ARCHIVED_RELATIONS_VANISH: PASS";

print "Computing independent toric kernel over ZZ";

needsPackage "Elimination";

W = ZZ[
    x0,x1,x2,x3,s,
    A,E0,E1,E2,E3,B0,B1,B2,B3,C,
    MonomialOrder => Eliminate 5
];
assert(coefficientRing W === ZZ);

aqEndpointParameterVars = take(gens W,5);
aqEndpointPresentationVars = drop(gens W,5);

aqEndpointGraphImages = {
    s,
    x0*s,
    x1*s,
    x2*s,
    x3*s,
    x1*x2*x3*s^2,
    x0*x2*x3*s^2,
    x0*x1*x3*s^2,
    x0*x1*x2*s^2,
    x0*x1*x2*x3*s^2
};

aqEndpointGraphEquations = ideal apply(
    toList(0..9),
    i -> aqEndpointPresentationVars#i - aqEndpointGraphImages#i
);

print "Eliminating five parameter variables over ZZ";
aqEndpointEliminatedIdeal = eliminate(aqEndpointParameterVars,aqEndpointGraphEquations);

aqEndpointBackMap = map(
    R,W,
    join(apply(5,i -> 0_R),gens R)
);
aqEndpointEmbedMap = map(W,R,aqEndpointPresentationVars);

K = aqEndpointBackMap aqEndpointEliminatedIdeal;

assert(aqEndpointEmbedMap(K) == aqEndpointEliminatedIdeal);
print "ELIMINATION_TRANSFER_EXACT: PASS";
print "INTEGRAL_GRAPH_ELIMINATION: PASS";

print "Independent kernel generators:";
print gens K;

assert(isSubset(I,K));
print "ARCHIVED_IDEAL_SUBSET_TORIC_KERNEL: PASS";

assert(isSubset(K,I));
print "TORIC_KERNEL_SUBSET_ARCHIVED_IDEAL: PASS";

assert(I == K);
print "AQARION_ZZ_ENDPOINT_TORIC_IDEAL_EQUALITY_PASS";
exit 0;
