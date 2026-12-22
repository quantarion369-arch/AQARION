# 3IA-001 — Combinatorial and radio-context audit of the 8-13-8-5-13-8 "3I/ATLAS" sequence claim

Register ID: AQ-SIG-001
Status: Audit complete (EXP-001 to EXP-007). No signal evidence.

## Claim audited
A social-media post, reported by news outlets on 2025-10-29, said 3I/ATLAS
emitted the pulse sequence 8, 13, 8, 5, 13, 8 at 1420 MHz. The original
post, its author, and any recording or timing data are unverified.

## What was tested
- EXP-001 to EXP-004: exact counts over 729 sequences from {5, 8, 13} and
  over the 60 orderings of the observed multiset.
- EXP-005: Pisano periods and ranks of apparition.
- EXP-006: modular adjacent-difference energy.
- EXP-007 (post-freeze): mining-adjusted comparison over a 289-property pool.

## Findings
- Every property found is unremarkable under a fixed-multiset null.
- Mining-adjusted, 289 of 729 sequences (39.6%) match or exceed the
  observed property-surprise score.
- Sum 55 is the multiset's invariant, not an ordering feature.

## Not tested
No recording, spectrum, or timestamp series exists in this repository, so
the physical claim is untested here. Published ATA, FAST and Breakthrough
Listen searches found no credible signals but do not test a single
non-periodic six-event transient.

## Provenance (standalone local repository, pre-move)
- Freeze commit: 297d1bb4b84cebbc14fcc284999a2121c3c8fe21
- Root checksums: d806d2161383b0f7903f29a61659cdf9a246fcca
- EXP-007: 2d94e88c4e92b1f6b260a87092daaa821c8858e9
These hashes refer to the standalone repository, not this repository.

## Reproduce
python EXP-00N/exp00N.py 2>&1 | tee EXP-00N/exp00N.out
Compare with the SHA256SUMS.txt and ROOT_AUDIT_SHA256SUMS.txt files.
