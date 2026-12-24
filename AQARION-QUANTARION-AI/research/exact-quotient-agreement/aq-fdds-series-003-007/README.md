# AQ-FDDS series 003-007

Exact finite-dynamics experiments on deterministic maps T: X -> X,
their partitions, and the Koopman pullback f -> f o T. Imported with the
original commit history (44aa9ae .. ac10615). Run any script with Python 3
and no extra packages; exact rational arithmetic is used throughout.

## Scope of each stage

| Stage | Subject | Domain checked | Label |
|--|--|--|--|
| 003-004 | exact enumeration and itinerary oracle | see `results/aq_fdds003_report.json` | [V] |
| 005 | refinement horizon vs. Koopman closure; a four-state delayed-growth witness | see `results/aq_fdds005_report*.json` | [V] |
| 006 | Koopman characteristic polynomial for all maps, n <= 5 (3413 maps = sum of n^n) | n <= 5 | [V] |
| 007 | spectra of the compressed operator C = (Q^T Q)^-1 Q^T K Q | n <= 4, 3984 map-partition pairs | [V] |

## AQ-FDDS-007 result (n <= 4)

- Forward-invariant partitions: 1836; non-forward-invariant: 2148.
- Divisible (chi_C divides chi_K): 2052. Of these, 1836 are forward-invariant
  and 216 are non-forward-invariant, so the 216 are accidental.
- Forward-invariant and not divisible: 0. Non-forward-invariant and
  not divisible: 1932.
- Smallest witness of non-divisibility: T = (0,0,1), blocks {0,2},{1}.
  chi_K = x^3 - x^2, chi_C = x^2 - x/2 - 1/2, remainder = x/4 - 1/4.

The implication "forward-invariant => chi_C | chi_K" follows from block-triangular
form on an invariant subspace; the enumeration checks it for n <= 4 only.

## Corrections

Commit ac10615 replaced the AQ-FDDS-007 witness receipt. The earlier receipt
printed a remainder of -1/4 - 3/4 x, which was wrong; the nondivisibility
conclusion is unaffected. The new check derives the polynomials from T by
Faddeev-LeVerrier (the main program uses permutation expansion).

## Limits

- Finite exhaustive checks are not proofs for arbitrary n.
- Not Lean-certified; no claim promotion is implied.
- The 3984 / 1836 / 2148 totals also appear in the parent README
  (`../README.md`). AQ-FDDS-007's invariance condition is the same condition
  as vanishing observable defect, so agreement is a consistency check
  between programs sharing a definition, not independent confirmation.
- `results/SHA256SUMS.txt` records an absolute path from the original device;
  use `results/IMPORT_SHA256SUMS.txt` to verify this copy:
  `sha256sum -c results/IMPORT_SHA256SUMS.txt`
