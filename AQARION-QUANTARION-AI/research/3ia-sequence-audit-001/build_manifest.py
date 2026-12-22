#!/usr/bin/env python3

from pathlib import Path
from hashlib import sha256
from datetime import date

ROOT = Path(__file__).resolve().parent
EXPERIMENTS = [f"EXP-{i:03d}" for i in range(1, 7)]

def file_hash(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

records = []

for exp in EXPERIMENTS:
    folder = ROOT / exp

    if not folder.is_dir():
        records.append((exp, None, "MISSING_DIRECTORY"))
        continue

    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts:
            continue

        records.append((
            exp,
            path.relative_to(ROOT).as_posix(),
            file_hash(path)
        ))

sums_path = ROOT / "SHA256SUMS.txt"
manifest_path = ROOT / "MANIFEST.md"

with sums_path.open("w") as f:
    for exp, relative, digest in records:
        if relative is None:
            f.write(f"MISSING_DIRECTORY  {exp}\n")
        else:
            f.write(f"{digest}  {relative}\n")

lines = [
    "# AQARION Sequence Investigation",
    "",
    f"Manifest date: {date.today().isoformat()}",
    "Sequence: (8, 13, 8, 5, 13, 8)",
    "",
    "## Experiment status",
    "",
    "| Experiment | Status |",
    "|---|---|",
    "| EXP-001 | PASS — original assertions |",
    "| EXP-002 | PASS — corrected script; preserve initial failed attempt |",
    "| EXP-003 | PASS — corrected prime-value ordering assertion |",
    "| EXP-004 | PASS — prime-mask enumeration |",
    "| EXP-005 | PASS — modular Fibonacci properties |",
    "| EXP-006 | PASS — corrected full-distribution assertions |",
    "",
    "## File inventory",
    "",
    "| Experiment | File | SHA-256 |",
    "|---|---|---|",
]

for exp, relative, digest in records:
    if relative is None:
        lines.append(f"| {exp} | DIRECTORY MISSING | — |")
    else:
        lines.append(f"| {exp} | `{relative}` | `{digest}` |")

lines += [
    "",
    "## EXP-006 authoritative receipt",
    "",
    "Passing script SHA-256:",
    "`35e9ad134821a4674f3b895270f39afddf485ccb88f63d36a66a84ed40c4e23c`",
    "",
    "Passing output SHA-256:",
    "`92028a6c37d108f10816a20eb25dc62e004a3a4c46dbaa1832ecd14e7bf1cf3b`",
    "",
    "## Scientific limitations",
    "",
    "- The alphabet and several statistics were selected after observing the sequence.",
    "- Exact combinatorial frequencies are descriptive conditional comparisons, not",
    "  discovery-level significance estimates.",
    "- The prime mask, Fibonacci-index sum, and modular properties are not independent",
    "  discoveries.",
    "- Moduli 31, 37, and 55 yield the same EXP-006 statistic because no modular",
    "  wrap-around occurs for the observed values.",
    "- EXP-006 modulo 13 reaches the maximum energy, tied by 6 of 60 arrangements.",
    "- EXP-001 through EXP-006 do not establish a physical signal, astronomical",
    "  origin, transmitter, or intentional encoding.",
    "- Failed runs must remain identifiable as failed attempts and must not be",
    "  substituted for corrected passing artifacts.",
    "",
    "## Reproducibility",
    "",
    "`SHA256SUMS.txt` contains the SHA-256 digest of each inventoried experiment file.",
    "The manifest and checksum file are generated separately and are not self-hashed.",
    "",
]

manifest_path.write_text("\n".join(lines) + "\n")

print("AQARION_MANIFEST_BUILD")
print("root:", ROOT)
print("files_inventoried:", sum(r[1] is not None for r in records))
print("missing_directories:", sum(r[1] is None for r in records))
print("manifest:", manifest_path)
print("checksums:", sums_path)
print("RESULT: MANIFEST GENERATED")
