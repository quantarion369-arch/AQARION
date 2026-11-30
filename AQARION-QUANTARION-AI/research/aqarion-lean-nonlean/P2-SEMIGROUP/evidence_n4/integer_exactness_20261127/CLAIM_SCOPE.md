P2 n=4 integer-exactness: CANDIDATE PROOF, not independently reviewed.
Machine-checked on device: d^2=0 over Z[x]; strand exactness (unit pivots) weight<=12;
S = cone ∩ Z^5 through weight 26; 22966 capped-facet profiles complete through weight 50;
integral homology torsion-free for all non-cone profiles; Betti table 1,14,35,35,14,1.
Argument steps NOT machine-checked: normality reduction (weight<=9), profile reduction (weight<=50),
comparison-map / minimal-cover induction, fields -> Z via universal coefficients.
Open: independent review; second system (Macaulay2/Normaliz/4ti2); facet completeness cross-check.
NOTE: delta14.out may predate the torsion correction (earlier script screened on a rational Betti zero).
Treat it as superseded by delta12_torsionfix_*.out and by the exact unit-pivot homology in types26.out.
irredZ.out (integer irredundancy of the 99 columns) is supporting evidence, not used by the proof.
FAMILY (p2_family.py, sha256 b4693b34..., general-n family inferred from the n=4 relations; definition NOT confirmed against the note):
n=3 and n=4: normality (parallelepiped), full profile enumeration to the weight bound, certificate True. Betti 1,9,16,9,1 and 1,14,35,35,14,1.
n=5: normality checked; Betti 1,20,64,90,64,20,1 computed for multidegrees with small heights only; Hilbert numerator matches; NO completeness certificate.
n=6 (sandbox only, not on device): 1,27,105,189,189,105,27,1; exploratory.
Cell formulas and totals (n-1)2^(n+1)+4 are fitted patterns, not theorems.

## Cross-check against the 14 Nov Macaulay2-checked complex (added 2026-11-29)
Script: p2_idealcmp.py; output: idealcmp.out.
Result over QQ only: the 14 first-differential generators of resolution_n4.json and of
AQARION-complete-complex-20261114T163933580791Z.json (sha256 1a9f22866a38f135859a41616f18a5756e7fdecc921a2f36b078c20db334a8a0)
generate the same ideal; both complexes are homogeneous and minimal, with identical graded free
modules. Hence they are isomorphic as minimal resolutions over QQ.
Not shown here: matrix-level identity over ZZ, any n other than 4, Lean formalization,
chain-level self-duality, novelty. Governance unchanged: FROZEN / EXACT / NO PROMOTION.

## Addendum 2 (2026-11-29): status of delta14.out and the second-system item
- delta14.out is SUPERSEDED. Its last line uses the older format (a single "nonzero" count); the
  current p2_delta.py prints per-field counts (nonzero_Q, nonzero_F2, nonzero_F3, nonzero_F5).
  Do not cite delta14.out as characteristic-independence evidence. The torsion-corrected run
  is delta12_torsionfix_*.out (weight 12). No corrected run to weight 14 is recorded.
- stageB14.out was empty (nohup banner only): no Stage B weight-14 result exists.
- Open item "second system" is partly addressed: the 14 Nov Macaulay2 run (rational homology,
  integral positive homology, endpoint equality) is on a complex isomorphic over QQ to
  resolution_n4.json (see the cross-check addendum). Transfer of the ZZ statements to
  resolution_n4.json is NOT established, since the comparison was made over QQ only.

## Addendum 3 (2026-11-29): ZZ ideal equality
Script: p2_idealcmp_zz.py; output: idealcmp_zz.out.
Over ZZ (lattice membership degree by degree): the 14 first-differential generators of resolution_n4.json and of
AQARION-complete-complex-20261114T163933580791Z.json generate the same ideal in ZZ[x] (14/14 in both directions).
Not shown: a comparison map with unimodular constant part, hence NO transfer of the Macaulay2 ZZ-exactness
result to resolution_n4.json. Governance unchanged: FROZEN / EXACT / NO PROMOTION.

## Addendum 4 (2026-11-29): comparison map over ZZ
Scripts: p2_compmap.py (lifting), p2_compmap_verify.py (independent verification and certificate).
Outputs: compmap.out, compmap_verify.out, compmap_cert.json (sha256 665cb18dfff703e1df8f0a179882eca708d8e46677db011b52698af02afb9927).
Result: a chain map from resolution_n4.json (sha256 c541b648ad707a413244f5b891263a44da5fe02b19c9ba88222254a0490aa76f)
to AQARION-complete-complex-20261114T163933580791Z.json (sha256 1a9f22866a38f135859a41616f18a5756e7fdecc921a2f36b078c20db334a8a0)
was constructed over ZZ, lifting the identity on the quotient. The chain-map identities were verified by full polynomial-matrix
products from the raw files; both complexes square to zero; the map preserves multidegree; all 54 constant blocks have
determinant +-1. Hence the two complexes are chain-isomorphic over ZZ[x].
Consequence (conditional): exactness of resolution_n4.json over ZZ follows from exactness of the reference complex over ZZ,
which rests on the preserved 14-17 Nov Macaulay2 record (its status files state mathematics_rerun=false). That record was
not rerun here.
Not established: any n other than 4, the argument steps listed above as not machine-checked, independent review, Lean
formalization, novelty. Governance unchanged: FROZEN / EXACT / NO PROMOTION.

## Addendum 5 (2026-11-30): degree cross-check
Script: degree_cross_check.py (run as: python3 degree_cross_check.py ../resolution_n4.json <path to reference complex>); output: degree_cross_check.out.
Independent multigraded Betti table via squarefree divisor complexes (Hochster-type formula), identical over F_2 and F_32003:
54 distinct multidegrees, per homological degree [1,11,15,15,11,1], Betti totals [1,14,35,35,14,1].
The generator multidegrees of resolution_n4.json and of the reference complex (sha256 1a9f2286...) both match this table exactly.
This is a necessary condition for exactness over those two fields, within the weight range scanned by the script; it is not a proof
and adds no integral claim. Governance unchanged: FROZEN / EXACT / NO PROMOTION.

## Addendum 5 (2026-11-30): degree cross-check
Script: degree_cross_check.py (run as: python3 degree_cross_check.py ../resolution_n4.json <path to reference complex>); output: degree_cross_check.out.
Independent multigraded Betti table via squarefree divisor complexes (Hochster-type formula), identical over F_2 and F_32003:
54 distinct multidegrees, per homological degree [1,11,15,15,11,1], Betti totals [1,14,35,35,14,1].
The generator multidegrees of resolution_n4.json and of the reference complex (sha256 1a9f2286...) both match this table exactly.
This is a necessary condition for exactness over those two fields, within the weight range scanned by the script; it is not a proof
and adds no integral claim. Governance unchanged: FROZEN / EXACT / NO PROMOTION.
