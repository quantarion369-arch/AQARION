from pathlib import Path
import json

H = Path.home()
MAIN = H / "aqarion_main"
AUDIT = H / "qh/proof_audit"

print("===== AQ-FDDS PACKAGE =====")
matches = [
    p for p in MAIN.rglob("*")
    if p.is_dir() and "aq-fdds-series-003-007" in p.name.lower()
]
if not matches:
    print("PACKAGE DIRECTORY NOT FOUND")
else:
    for root in matches[:3]:
        print("PATH:", root)
        files = [p for p in root.rglob("*") if p.is_file()
                 and ".git" not in p.parts]
        print("FILE COUNT:", len(files))
        for p in sorted(files)[:30]:
            print(" ", p.relative_to(root))
        for name in ("README.md", "readme.md"):
            f = root / name
            if f.exists():
                print("\n--- README ---")
                print("\n".join(f.read_text(errors="replace").splitlines()[:55]))
                break

print("\n===== AQ-TWOE PAIRED FILES =====")
for pattern in (
    "*paired_progression*",
    "*branch_audit*",
    "*source_index*",
):
    found = sorted(AUDIT.glob(pattern))
    print("\n", pattern, "COUNT:", len(found))
    for p in found:
        print(" ", p.name, "bytes:", p.stat().st_size)

for name in (
    "aq_two_row_paired_progression.py",
    "aq_two_row_paired_progression.json",
    "aq_two_row_branch_audit.py",
):
    p = AUDIT / name
    if not p.exists():
        continue
    print("\n---", name, "---")
    if p.suffix == ".py":
        lines = p.read_text(errors="replace").splitlines()
        print("\n".join(lines[:65]))
    elif p.suffix == ".json":
        try:
            d = json.loads(p.read_text())
            for key, value in d.items():
                if key in ("examples", "exceptions"):
                    print(key, "count:", len(value))
                else:
                    print(key, json.dumps(value)[:1400])
        except Exception as e:
            print("JSON READ ERROR:", e)

print("\n===== END =====")
