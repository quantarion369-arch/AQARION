# AQARION — Quotient-History Classification

Research package for finite partition histories induced by endofunctions.

## Main result: Theorem U

Status: **P conditional** on the previously audited admissibility and
two-level arguments. This is not machine-checked Lean/Coq proof and is
not claimed as refereed.

The unrestricted criterion uses admissibility together with relaxed
two-level solvability. The relaxed condition removes the singleton-class
source-image coverage gate. It does not remove capacity constraints for
target classes containing multiple seed blocks, nor the later history
recurrence and terminal-stability requirements.

Coverage-gated and unrestricted realizability are distinct predicates.

## Finite computational evidence (CV)

Recorded unrestricted admissible-chain counts:

| m | Count |
|---:|---:|
| 2 | 2 |
| 3 | 4 |
| 4 | 11 |
| 5 | 28 |
| 6 | 82 |
| 7 | 233 |

Recorded relaxed construction checks at m=5,6,7: 27, 81, 232
nontrivial chains, respectively, with zero reported construction/history
verification failures. These are finite checks, not proof of the theorem.

The direct hyperedge rerun is preserved in `bd2.log`. Its five cases
include a prefix-feasible instance with 2592 prefix realizations and
zero terminal-stable realizations.

## Boundaries

- Full obstruction classification: OPEN.
- Coverage normalization: DISP; not assumed by Theorem U.
- Unrestricted m=8 count: not established here.
- No conclusion for m >= 9.
- No novelty or priority claim.
- Computation is not proof.

## Reproducibility

The source workspace was `~/qh`, which is not a Git repository.
Included scripts and their original SHA-256 values are recorded in
`SOURCE-SHA256SUMS.txt`. The package checksum manifest is
`SHA256SUMS.txt`.

Some audit scripts use source-string patching and shared definitions;
they should not be mistaken for independent implementations.
