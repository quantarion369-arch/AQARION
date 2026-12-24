# AQ-TWOE verification package

Seven source scripts copied unchanged from the Termux research workspace.

## Scripts
- aq_twoe_bfs_audit.py
- aq_twoe_quotient_audit.py
- aq_twoe_path_audit.py
- aq_twoe_chronology_audit.py
- aq_twoe_component_structure.py
- aq_twoe_two_row_audit.py
- aq_twoe_normalized_domains.py

## Reproduction
Run from this directory:

    python scripts/aq_twoe_bfs_audit.py
    python scripts/aq_twoe_quotient_audit.py
    python scripts/aq_twoe_path_audit.py
    python scripts/aq_twoe_chronology_audit.py
    python scripts/aq_twoe_component_structure.py
    python scripts/aq_twoe_two_row_audit.py
    python scripts/aq_twoe_normalized_domains.py

Some scripts import another script by module name. Run from scripts/
when necessary.

The source hashes identify the copied files; they are not execution
receipts. Historical finite results are not claimed as freshly reproduced.
No Lean or Coq verification is claimed.
