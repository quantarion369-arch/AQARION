# AQARION Sequence Investigation — Audit Supplement

## Frozen phase
EXP-001 through EXP-006.

## Authoritative EXP-006
Script:
35e9ad134821a4674f3b895270f39afddf485ccb88f63d36a66a84ed40c4e23c

Output:
92028a6c37d108f10816a20eb25dc62e004a3a4c46dbaa1832ecd14e7bf1cf3b

## Failed-run provenance
- EXP-002 original failure: original script/output were not preserved
  as separate immutable artifacts.
- EXP-006 syntax failures: two failed attempts preceded the passing
  corrected script. Their terminal errors were observed, but the
  corresponding stdout files do not constitute complete error logs.
- EXP-006 exp006.out must be inspected and classified separately.
- Corrected outputs must not be substituted for failed-run records.

## Builder provenance
build_manifest.py is a root-level file and is not included in the
15-file experiment inventory. Its hash must be recorded separately.

## Statistical limitations
- The sequence and alphabet were identified before these tests
  were designed; selection effects remain.
- Exact permutation frequencies are conditional descriptive results.
- EXP-006 modulo 13 has observed energy 109, tied by 6 of 60
  fixed-multiset permutations.
- Moduli 31, 37, and 55 produce identical EXP-006 distributions
  because the modular distance reduces to ordinary absolute
  differences for the observed values.
- No physical recording, spectrum, timestamp series, or independently
  authenticated signal source has been established by these experiments.
- No discovery-level significance or astronomical origin is claimed.

## Unsupported numerical claims
Any claimed mining-adjusted percentage must be accompanied by its
exact algorithm, search space, null model, source code, and output.
It is not accepted as a result of EXP-001 through EXP-006 unless
independently reproduced.
