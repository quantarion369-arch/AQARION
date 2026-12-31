AQARION independent homology handoff

Run on a machine with Python 3 and Macaulay2 already installed:

    python3 run_check.py

No Python packages are required by the runner.
No software is downloaded or installed.

The test computes homology of the supplied archived differential matrices.
It does not substitute a newly computed resolution.

PASSED requires:
- M2 process exits successfully;
- all generated assertions pass;
- the final homology success marker is printed;
- script and archive hashes remain unchanged.

PENDING_EXTERNAL_EXECUTION is not a homology result.
An execution failure is not automatically nonzero homology.
Review the log to distinguish syntax, resources, interruption, and mathematics.

Governance remains FROZEN / EXACT / NO PROMOTION.
