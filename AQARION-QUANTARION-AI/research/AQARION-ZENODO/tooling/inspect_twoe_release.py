from pathlib import Path
import hashlib
import json

root = Path.home()
audit = root / "qh/proof_audit"
release = root / "qh/zenodo_first_release"

files = [
    audit / "aq_two_row_paired_progression.py",
    audit / "aq_two_row_paired_progression.json",
    audit / "aq_two_row_paired_progression.out",
]

def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

print("=== FILE INVENTORY ===")
for p in files:
    if p.exists():
        print(f"{p.name}: {p.stat().st_size} bytes SHA256={sha(p)}")
    else:
        print(f"MISSING: {p}")

print("\n=== COMPLETE PYTHON SOURCE ===")
src = files[0]
if src.exists():
    print(src.read_text(errors="replace"))

print("\n=== JSON STRUCTURE ===")
jp = files[1]
if jp.exists():
    data = json.loads(jp.read_text())
    print("Top-level keys:", list(data))
    for k, v in data.items():
        if isinstance(v, dict):
            print(f"\n{k}:")
            for sk, sv in v.items():
                if isinstance(sv, (dict, list)):
                    print(f"  {sk}: type={type(sv).__name__}, "
                          f"length={len(sv)}")
                else:
                    print(f"  {sk}: {sv}")
        elif isinstance(v, list):
            print(f"{k}: list length={len(v)}")
            if v:
                print("  first item:", v[0])
        else:
            print(f"{k}: {v}")

print("\n=== EXISTING AQ-FDDS RELEASE ===")
pkg = (root / "aqarion_main/AQARION-QUANTARION-AI/"
       "research/exact-quotient-agreement/"
       "aq-fdds-series-003-007")
manifest = pkg / "results/IMPORT_SHA256SUMS.txt"

print("Package exists:", pkg.is_dir())
if pkg.is_dir():
    print("Package files:", sum(p.is_file() for p in pkg.rglob("*")))
print("Portable manifest exists:", manifest.is_file())

archive = release / "AQ-FDDS-Series-003-007-v1.0.0.zip"
print("Original ZIP exists:", archive.is_file())
if archive.is_file():
    print("ZIP bytes:", archive.stat().st_size)
    print("ZIP SHA256:", sha(archive))

print("\n=== END INSPECTION ===")
