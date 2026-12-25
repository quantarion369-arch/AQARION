from pathlib import Path
import ast
import hashlib
import json
import shutil
import subprocess
import zipfile

HOME = Path.home()
REPO = HOME / "aqarion_main"
REL = Path(
    "AQARION-QUANTARION-AI/research/"
    "exact-quotient-agreement/aq-fdds-series-003-007"
)
PKG = REPO / REL
OUT = HOME / "qh/zenodo_first_release"
NAME = "AQ-FDDS-Series-003-007-v1.0.0"
ZIP_PATH = OUT / f"{NAME}.zip"

def run(args, cwd):
    p = subprocess.run(
        args, cwd=cwd, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if p.returncode:
        raise RuntimeError(p.stderr or p.stdout)
    return p.stdout.strip()

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

OUT.mkdir(parents=True, exist_ok=True)

# Refuse to package an uncommitted repository state.
status = run(["git", "status", "--porcelain"], REPO)
if status:
    raise SystemExit("STOP: repository has uncommitted changes:\n" + status)

commit = run(["git", "rev-parse", "HEAD"], REPO)
tracked = run(["git", "ls-files", str(REL)], REPO).splitlines()
files = [REPO / p for p in tracked]

if len(files) != 33:
    raise SystemExit(f"STOP: expected 33 tracked package files; found {len(files)}")

if any(not p.is_file() for p in files):
    raise SystemExit("STOP: one or more tracked package files are missing")

# Verify the package's imported checksum manifest.
run(["sha256sum", "-c", "results/IMPORT_SHA256SUMS.txt"], PKG)

scripts = sorted(PKG.glob("*.py"))
reports = sorted((PKG / "results").glob("*.json"))

if len(scripts) != 6 or len(reports) != 6:
    raise SystemExit("STOP: expected six Python scripts and six JSON reports")

for p in scripts:
    ast.parse(p.read_text())

for p in reports:
    json.loads(p.read_text())

license_file = REPO / "LICENSE"
if not license_file.is_file():
    raise SystemExit("STOP: root LICENSE file missing")

release_note = """# AQ-FDDS Series 003–007 — Zenodo Release

This archive contains the AQ-FDDS finite-dynamics research series,
stages 003 through 007.

The package studies deterministic maps on finite sets, partitions,
partition refinement, and Koopman pullback operators. It includes
Python source programs, result reports, CSV data, logs, and checksum
manifests.

## Scope

- Stages 003–004: exact enumeration and an itinerary oracle.
- Stage 005: refinement horizon versus Koopman closure, including a
  four-state delayed-growth witness.
- Stage 006: Koopman characteristic-polynomial computations for
  all maps in the stated finite range n <= 5.
- Stage 007: compressed-operator spectral computations for the
  stated finite range n <= 4.

The exact ranges and reported counts are documented in the package
README and result files.

## Evidence status and limitations

These are finite computational experiments and audits. Exhaustive
verification over a stated finite range does not establish a claim
for arbitrary finite sets or arbitrary n.

This package is not Lean-certified. No general theorem is promoted
to formally verified status by this release.

The AQ-FDDS-007 README documents a correction to an earlier witness
receipt. The corrected remainder is x/4 - 1/4. The package retains
its correction history and verification artifacts.

The README also explains that some checks share definitions and
therefore are consistency checks rather than independent confirmation.

## Reproduction

Use Python 3 with no additional packages. Run the scripts from the
package directory as documented in README.md.

Verify the imported package files with:

    sha256sum -c results/IMPORT_SHA256SUMS.txt

## Provenance

The package files are preserved from the AQARION Git repository.
The accompanying provenance manifest records the source snapshot
commit and SHA-256 hashes.

Source repository:
https://github.com/quantarion369-arch/AQARION

## License

MIT License. See LICENSE.
"""

manifest_lines = [
    "AQ-FDDS SERIES 003–007 — RELEASE PROVENANCE",
    f"Source repository: https://github.com/quantarion369-arch/AQARION",
    f"Source commit: {commit}",
    f"Package path in repository: {REL}",
    f"Tracked original package files: {len(files)}",
    "",
    "SHA-256 of original package files:"
]

for p in sorted(files):
    manifest_lines.append(f"{sha(p)}  {p.relative_to(REPO)}")

manifest_lines += [
    "",
    f"Root license SHA-256: {sha(license_file)}",
    "The original 33 package files were copied without modification."
]

# Build in a temporary staging directory; never write into the repo.
import tempfile

with tempfile.TemporaryDirectory(dir=OUT) as temp:
    stage = Path(temp) / "aq-fdds-series-003-007"
    stage.mkdir()

    for p in files:
        rel = p.relative_to(PKG)
        dest = stage / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)

    shutil.copy2(license_file, stage / "LICENSE")
    (stage / "ZENODO_RELEASE_NOTES.md").write_text(release_note)
    (stage / "ZENODO_PROVENANCE.txt").write_text(
        "\n".join(manifest_lines) + "\n"
    )

    if ZIP_PATH.exists():
        ZIP_PATH.unlink()

    with zipfile.ZipFile(
        ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED
    ) as z:
        for p in sorted(stage.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(Path(temp)))

archive_sha = sha(ZIP_PATH)
(OUT / f"{NAME}.sha256").write_text(
    f"{archive_sha}  {ZIP_PATH.name}\n"
)

metadata = {
    "upload_type": "software",
    "title": (
        "AQ-FDDS Series 003–007: Exact Finite-Dynamics "
        "Experiments on Deterministic Maps, Partitions, "
        "and Koopman Pullbacks"
    ),
    "creators": [{"name": "James Aaron"}],
    "description": (
        "A reproducible software and data package containing "
        "five stages of exact finite-dynamics computational "
        "experiments concerning deterministic maps on finite "
        "sets, partitions, and Koopman pullback operators. "
        "Includes Python source, finite result reports, CSV "
        "data, logs, checksum manifests, release notes, and "
        "provenance information. These are finite computational "
        "audits over the ranges stated in the included README; "
        "they are not proofs for arbitrary n and are not "
        "Lean-certified. The AQ-FDDS-007 correction history and "
        "limitations are documented in the archive. "
        f"Source snapshot: AQARION commit {commit}. "
        "The archive is released under the MIT License."
    ),
    "publication_date": "2026-12-24",
    "version": "1.0.0",
    "license": "MIT",
    "access_right": "open",
    "keywords": [
        "finite dynamical systems",
        "Koopman operator",
        "deterministic maps",
        "partition refinement",
        "exact computation",
        "reproducible mathematics"
    ],
    "related_identifiers": [{
        "identifier": "https://github.com/quantarion369-arch/AQARION",
        "relation": "isSupplementTo",
        "scheme": "url"
    }]
}

metadata_path = OUT / f"{NAME}-zenodo-metadata.json"
metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")

print("ZENODO RELEASE ARCHIVE CREATED")
print("Source commit:", commit)
print("Original package files:", len(files))
print("Python scripts:", len(scripts))
print("JSON reports:", len(reports))
print("Original checksum manifest: PASS")
print("Repository state: CLEAN")
print("Archive:", ZIP_PATH)
print("Archive bytes:", ZIP_PATH.stat().st_size)
print("Archive SHA256:", archive_sha)
print("Metadata draft:", metadata_path)
print("No repository files modified.")
