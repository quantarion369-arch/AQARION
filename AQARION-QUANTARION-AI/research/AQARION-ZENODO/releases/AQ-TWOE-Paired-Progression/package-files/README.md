# AQ-TWOE Paired-Progression Audit

## Scope

This package checks paired progression properties in a finite
projection of an existing AQ-TWOE two-row branch dataset.

The projection contains 2,936 component records, with 734 records
for each of h = 4, 8, 16, 32.

For each component and each of the early and late edge families,
the verifier checks:

1. The number of indexed edges is q = h/2 - 1.
2. Consecutive k-values differ by d = 2A - B.
3. Consecutive x-coordinates have absolute difference d.
4. Consecutive y-coordinates have absolute difference d.
5. The sign of successive x-differences is constant.
6. The sign of successive y-differences is constant.

## Reproduction

Requires Python 3.8 or later. No third-party packages are needed.

From this directory, run:

    python verify_paired_progression.py

The verifier reads input_projection.json relative to its own location
and writes verification.json.

## Projection provenance

The projection was extracted from:

    aq_two_row_branch_full_records.json

Original source size: 15,154,778 bytes
Original source SHA-256:
1ebc27f30b174b3092f2189950b055d1408df5b8a7dcc73d381837dc71bafbc7

Projection size: 1,754,542 bytes
Projection SHA-256:
e8669dc07211dd56c391287af9109b888ab40fd912a02691f918ce546636f82a

The extraction audit checked every retained field against the
original source. Recomputed paired-progression summaries matched
the original summary, with zero exceptions.

## Important limitation

This projection preserves the fields needed for the paired-
progression checks. It does not reconstruct the original graph,
its connected components, or the process that generated the
full-record dataset. The original full dataset is not included.

## Evidence classification

This is a finite computational verification over the supplied
2,936 records. It is not a proof for arbitrary parameters,
and it is not a Lean-verified theorem.

## License

This release is distributed under the MIT License.

Copyright (c) 2026 James Aaron Skaggs (AQARION & QUANTARION AI).
See the accompanying LICENSE file for the complete terms. This notice
applies to materials owned by the copyright holder and does not relicense
third-party material that may be separately identified.
