from pathlib import Path
import subprocess

H = Path.home()
targets = {
    "MAIN REPO": H / "aqarion_main",
    "PROOF AUDIT": H / "qh/proof_audit",
    "HISTORY CLASSIFICATION": H / "qh/history_classification",
    "AQARION QUOTIENT HISTORY": H / "AQARION-QUOTIENT-HISTORY",
}

terms = ("twoe", "two_row", "paired", "source_index",
         "fdds", "readme", "manifest", "verify", "receipt")

for label, root in targets.items():
    print(f"\n[{label}] {root}")
    if not root.exists():
        print("NOT FOUND")
        continue

    if (root / ".git").exists():
        for args in (
            ["git", "rev-parse", "--short=12", "HEAD"],
            ["git", "status", "--short"],
        ):
            p = subprocess.run(args, cwd=root, capture_output=True, text=True)
            print(("COMMIT: " if args[1] == "rev-parse" else "GIT STATUS: "),
                  p.stdout.strip() or "CLEAN")

    matches = []
    for f in root.rglob("*"):
        if not f.is_file() or any(x in (".git", "__pycache__") for x in f.parts):
            continue
        if any(t in str(f.relative_to(root)).lower() for t in terms):
            matches.append(f)

    print("MATCHING FILES:", len(matches))
    for f in sorted(matches)[:12]:
        print(" ", f.relative_to(root))
    if len(matches) > 12:
        print("  ...", len(matches) - 12, "more")

print("\n[END]")
