from pathlib import Path
import hashlib
import subprocess

HOME = Path.home()

CANDIDATES = [
    HOME / "aqarion_main",
    HOME / "qh" / "proof_audit",
    HOME / "qh" / "history_classification",
    HOME / "AQARION-QUOTIENT-HISTORY",
]

KEYWORDS = (
    "twoe", "two_row", "paired_progression",
    "source_index", "fdds", "README", "LICENSE",
    "manifest", "receipt", "verify", "audit",
)

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def run(args, cwd):
    try:
        p = subprocess.run(
            args, cwd=cwd, text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=15
        )
        return p.stdout.strip()
    except Exception as e:
        return str(e)

def show_repo(repo):
    if not repo.is_dir():
        return

    print("\n===== LOCATION:", repo, "=====")
    if (repo / ".git").exists():
        print("COMMIT:", run(["git", "rev-parse", "--short=12", "HEAD"], repo))
        print("BRANCH:", run(["git", "branch", "--show-current"], repo))
        print("STATUS:")
        print(run(["git", "status", "--short"], repo) or "CLEAN")

    files = []
    for p in repo.rglob("*"):
        if not p.is_file():
            continue
        if any(x in {".git", "__pycache__", "node_modules"} for x in p.parts):
            continue
        rel = str(p.relative_to(repo))
        low = rel.lower()
        if any(k in low for k in KEYWORDS):
            files.append(p)

    for p in sorted(files):
        try:
            size = p.stat().st_size
            digest = sha(p)
            print(f"FILE {p.relative_to(repo)} | bytes={size} | sha256={digest}")
            if p.name.lower() in ("readme.md", "license", "zenodo.json"):
                try:
                    lines = p.read_text(errors="replace").splitlines()
                    print("  PREVIEW:")
                    for line in lines[:24]:
                        print("   ", line[:220])
                except Exception:
                    pass
        except OSError as e:
            print("READ_ERROR:", p, e)

def main():
    print("AQARION ZENODO FIRST RELEASE INVENTORY")
    print("READ ONLY — no research files modified")
    for repo in CANDIDATES:
        show_repo(repo)

    print("\n===== POSSIBLE AQ-FDDS PACKAGE LOCATIONS =====")
    root = HOME / "aqarion_main"
    if root.exists():
        for p in root.rglob("*aq-fdds-series-003-007*"):
            if p.is_dir():
                print(p)
                for f in sorted(p.rglob("*")):
                    if f.is_file() and ".git" not in f.parts:
                        print(" ", f.relative_to(root),
                              "bytes=", f.stat().st_size,
                              "sha256=", sha(f))

    print("\n===== END =====")

if __name__ == "__main__":
    main()
