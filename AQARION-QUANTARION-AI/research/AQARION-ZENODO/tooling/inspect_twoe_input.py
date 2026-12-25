import json
import hashlib
from pathlib import Path
from collections import Counter

p = Path.home() / "qh/proof_audit/aq_two_row_branch_full_records.json"

print("EXISTS:", p.exists())
if not p.exists():
    raise SystemExit("Full-records input missing")

print("BYTES:", p.stat().st_size)
print("SHA256:", hashlib.sha256(p.read_bytes()).hexdigest())

data = json.loads(p.read_text())
print("RECORDS:", len(data))
print("CASE COUNTS:", dict(Counter(
    r.get("case", "MISSING") for r in data
)))
print("TOP-LEVEL RECORD KEYS:",
      sorted({k for r in data for k in r}))
print("CROSS-EDGE RECORD KEYS:",
      sorted({k for r in data
              for e in r.get("cross_edge_records", [])
              for k in e}))
print("FAMILY COUNTS:", dict(Counter(
    e.get("family", "MISSING")
    for r in data
    for e in r.get("cross_edge_records", [])
)))
print("FIRST RECORD:")
print(json.dumps(data[0], indent=2)[:5000] if data else "EMPTY")
print("INSPECTION COMPLETE")
