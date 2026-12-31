# Computational receipts

## Unrestricted counts (CV)

m=2..7: 2, 4, 11, 28, 82, 233.

## Relaxed construction checks (CV)

m=5: 27 nontrivial chains, zero reported failures.
m=6: 81 nontrivial chains, zero reported failures.
m=7: 232 nontrivial chains, zero reported failures.

The relaxed checker omits the gated source-image coverage assertion.
It still checks the constructed map against the requested history.
These results are project-recorded finite checks; this package does not
claim that the full original run logs for every count are included.

## Direct hyperedge rerun

See `bd2.log`. The five recorded prefix/terminal pairs are:
0/0, 0/0, 2592/0, 9/9, and 32/8.
This is CV for those five instances only.
