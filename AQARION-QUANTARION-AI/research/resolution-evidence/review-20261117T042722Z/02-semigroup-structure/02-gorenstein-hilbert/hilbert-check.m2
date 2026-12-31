
R = QQ[A,E0,E1,E2,E3,B0,B1,B2,B3,C, Degrees=>{1,1,1,1,1,2,2,2,2,2}];
U = QQ[x0,x1,x2,x3,s];
phi = map(U,R,{s,x0*s,x1*s,x2*s,x3*s,x1*x2*x3*s^2,x0*x2*x3*s^2,x0*x1*x3*s^2,x0*x1*x2*s^2,x0*x1*x2*x3*s^2});
J = ker phi;
assert(isHomogeneous J);
Q = R/J;
assert(dim Q == 5);

z = (degreesRing R)_0;
hs = hilbertSeries Q;
pn = poincare Q;
cancelFactor = (1-z)^2*(1-z^2)^3;
h = pn // cancelFactor;

assert(pn == h*cancelFactor);
assert(h == 1+2*z+6*z^2+2*z^3+z^4);

hCoeffs = apply(toList(0..4), i -> coefficient(z^i,h));
assert(hCoeffs == reverse hCoeffs);

print "=== FRESH TORIC KERNEL ===";
print gens J;
print "=== HILBERT SERIES ===";
print hs;
print "=== WEIGHTED NUMERATOR ===";
print h;
print "=== NUMERATOR COEFFICIENTS ===";
print hCoeffs;
print "WEIGHTED DENOMINATOR: (1-z)^3*(1-z^2)^2";
print "AQARION_WEIGHTED_HILBERT_SYMMETRY_QQ_PASS";
exit 0;
