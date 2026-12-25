from pathlib import Path
import shutil
import hashlib
import json
import sys

HOME = Path.home()
SRC = HOME / "qh/zenodo_first_release"
REPO = HOME / "aqarion_main/AQARION-QUANTARION-AI"
DEST = REPO / "research/AQARION-ZENODO"

def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

if not SRC.is_dir() or not REPO.is_dir():
    sys.exit("ERROR: source or repository directory missing")

source_files = sorted(p for p in SRC.rglob("*") if p.is_file())
if len(source_files) != 18:
    sys.exit(f"STOP: expected 18 source files; found {len(source_files)}")

# Create organized archive directories.
directories = [
    "source-material/zenodo_first_release",
    "releases/AQ-FDDS-Series-003-007",
    "releases/AQ-TWOE-Paired-Progression",
    "metadata",
    "tooling",
    "audit-history",
    "manifests",
    "community",
    "publication-planning",
    "team-briefs",
]

for d in directories:
    (DEST / d).mkdir(parents=True, exist_ok=True)

def safe_copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if sha(src) != sha(dst):
            raise RuntimeError("Destination conflict; refusing overwrite: " + str(dst))
        return "already-identical"
    shutil.copy2(src, dst)
    if sha(src) != sha(dst):
        raise RuntimeError("Copy verification failed: " + str(dst))
    return "copied"

# 1. Preserve all original source material in its original layout.
for p in source_files:
    rel = p.relative_to(SRC)
    safe_copy(p, DEST / "source-material/zenodo_first_release" / rel)

# 2. Curated AQ-FDDS release.
safe_copy(
    SRC / "AQ-FDDS-Series-003-007-v1.0.0.zip",
    DEST / "releases/AQ-FDDS-Series-003-007/AQ-FDDS-Series-003-007-v1.0.0.zip"
)
safe_copy(
    SRC / "AQ-FDDS-Series-003-007-v1.0.0-zenodo-metadata.json",
    DEST / "metadata/AQ-FDDS-Series-003-007-v1.0.0-zenodo-metadata.json"
)
safe_copy(
    SRC / "AQ-FDDS-Series-003-007-v1.0.0.sha256",
    DEST / "releases/AQ-FDDS-Series-003-007/AQ-FDDS-Series-003-007-v1.0.0.sha256"
)

# 3. Curated AQ-TWOE release archive and reproducibility materials.
twoe_zip = SRC / "AQ-TWOE-Paired-Progression-v1.0.0.zip"
safe_copy(
    twoe_zip,
    DEST / "releases/AQ-TWOE-Paired-Progression/AQ-TWOE-Paired-Progression-v1.0.0.zip"
)

candidate = SRC / "twoe_candidate"
for p in sorted(candidate.iterdir()):
    if p.is_file():
        safe_copy(
            p,
            DEST / "releases/AQ-TWOE-Paired-Progression/package-files" / p.name
        )

# 4. Build scripts and inspection tools.
tool_names = [
    "build_first_zenodo_release.py",
    "build_twoe_projection.py",
    "compact_release_check.py",
    "final_candidate_check.py",
    "inspect_twoe_input.py",
    "inspect_twoe_release.py",
    "zenodo_release_inventory.py",
]
for name in tool_names:
    p = SRC / name
    if p.is_file():
        safe_copy(p, DEST / "tooling" / name)

# 5. Preserve the large historical inventory output.
p = SRC / "zenodo_release_inventory.out"
if p.is_file():
    safe_copy(p, DEST / "audit-history" / p.name)

# 6. Copy this consolidation script into tooling for provenance.
self = Path(__file__).resolve()
safe_copy(self, DEST / "tooling" / self.name)

# 7. Write archive README.
readme = """# AQARION Zenodo Research Archive

This directory organizes AQARION research materials prepared for
Zenodo deposits and public research dissemination.

## Roles

- GitHub repository: authoritative source and development history.
- This directory: organized Zenodo preparation, release artifacts,
  metadata, provenance, and publication planning.
- Zenodo: destination for stable, versioned public deposits.

## Release status

### AQ-FDDS Series 003-007
A finite computational research package. Its supplied description,
finite ranges, correction history, and limitations must accompany
the deposit. It is not Lean-certified.

### AQ-TWOE Paired-Progression
A finite computational verification over 2,936 projected component
records, with zero exceptions in the stated checks. The projection
does not reconstruct the original graph-component generation.
The general progression formula remains conjectural.

## Evidence policy

P = mathematically proved.
FV = formally verified.
CV = computationally verified on a stated finite domain.
CONJ = conjecture.
OPEN = unresolved.
DISP = disproved or refuted.

Computation is not proof. Finite exhaustive verification does not
establish arbitrary-n claims. No peer review is implied by archive
inclusion or Zenodo deposition.

## Directory guide

- releases/: curated release archives and package files.
- metadata/: deposit metadata drafts.
- tooling/: scripts used in preparation and inspection.
- audit-history/: historical inventory outputs.
- source-material/: exact copy of the original Zenodo preparation
  directory, retaining its relative paths.
- team-briefs/: project decisions and research status briefs.
- manifests/: archive-wide integrity manifests.
- community/: Zenodo community planning.
- publication-planning/: manuscript and external-review planning.

Original Termux files are retained. This archive is a copy, not
a replacement for the working source material.

## Licensing

Licenses must be checked per release and per artifact. Do not infer
that a repository-level license automatically covers every dataset,
manuscript, or third-party component.
"""
rp = DEST / "README.md"
if not rp.exists():
    rp.write_text(readme, encoding="utf-8")
elif rp.read_text(encoding="utf-8") != readme:
    raise RuntimeError("Existing README differs; refusing overwrite")

# 8. Generate a manifest over all archive files except the manifest itself.
manifest = DEST / "manifests/AQARION-ZENODO-SHA256SUMS.txt"
entries = []
for p in sorted(DEST.rglob("*")):
    if not p.is_file() or p == manifest:
        continue
    entries.append(f"{sha(p)}  {p.relative_to(DEST).as_posix()}")

manifest.write_text("\n".join(entries) + "\n", encoding="utf-8")

# 9. Verify all original source files against the preserved snapshot.
verified = 0
for p in source_files:
    rel = p.relative_to(SRC)
    copied = DEST / "source-material/zenodo_first_release" / rel
    if not copied.is_file() or sha(p) != sha(copied):
        raise RuntimeError("Source snapshot mismatch: " + str(rel))
    verified += 1

# Verify the archive-wide manifest.
for line in manifest.read_text().splitlines():
    expected, rel = line.split("  ", 1)
    p = DEST / rel
    if not p.is_file() or sha(p) != expected:
        raise RuntimeError("Archive manifest mismatch: " + rel)

print(json.dumps({
    "status": "PASS",
    "destination": str(DEST),
    "original_source_files": len(source_files),
    "original_source_bytes": sum(p.stat().st_size for p in source_files),
    "source_snapshot_files_verified": verified,
    "archive_file_count_excluding_manifest": len(entries),
    "archive_manifest": str(manifest),
    "manifest_entries_verified": len(entries),
    "originals_modified": False,
    "originals_deleted": False,
}, indent=2))
