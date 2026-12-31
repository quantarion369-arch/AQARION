#!/usr/bin/env python3
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

here = Path(__file__).resolve().parent
script = here / "homology_check_fixed.m2"
archive = here / "AQARION-complete-complex-20261114T163933580791Z.json"
manifest = json.loads(
    (here / "handoff-manifest.json").read_text()
)
marker = "AQARION_GIVEN_COMPLEX_QQ_HOMOLOGY_PASS"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(value):
    target = here / "independent-system-status.json"
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(target)

if sha(script) != manifest["generated_script_sha256"]:
    raise SystemExit("SCRIPT HASH MISMATCH")
if sha(archive) != manifest["archive_sha256"]:
    raise SystemExit("ARCHIVE HASH MISMATCH")

state = {
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "archive_sha256": sha(archive),
    "script_sha256": sha(script),
    "status": "PENDING_EXTERNAL_EXECUTION",
    "homology_verified": False,
    "field": "QQ",
    "governance": "FROZEN / EXACT / NO PROMOTION",
}

m2 = shutil.which("M2")
if m2 is None:
    state["reason"] = "M2 executable not found; no installation attempted"
    save(state)
    print(json.dumps(state, indent=2))
    print("\nPackage is ready for a machine with Macaulay2.")
    raise SystemExit(0)

state["executable"] = m2
state["status"] = "RUNNING"
save(state)

version = subprocess.run(
    [m2, "--version"],
    capture_output=True,
    text=True,
)
(here / "macaulay2-version.txt").write_text(
    version.stdout + version.stderr
)
if version.returncode != 0:
    state["status"] = "TOOL_STARTUP_FAILED"
    state["returncode"] = version.returncode
    save(state)
    raise SystemExit(1)

print("Macaulay2 version:", version.stdout.strip(), flush=True)
print("Running the GIVEN archived complex...", flush=True)

process = None
seen_marker = False
try:
    with (here / "macaulay2-homology.log").open("w") as log:
        process = subprocess.Popen(
            [m2, "--script", script.name],
            cwd=str(here),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        for line in process.stdout:
            print(line, end="", flush=True)
            log.write(line)
            log.flush()
            if line.strip() == marker:
                seen_marker = True

        code = process.wait()

    state["returncode"] = code
    state["success_marker_seen"] = seen_marker
    state["homology_verified"] = code == 0 and seen_marker
    state["status"] = (
        "PASSED"
        if state["homology_verified"]
        else "FAILED_OR_INCOMPLETE"
    )

except BaseException as error:
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    state["status"] = "INTERRUPTED_OR_EXECUTION_ERROR"
    state["error"] = repr(error)
    raise

finally:
    state["finished_utc"] = datetime.now(timezone.utc).isoformat()
    if sha(script) != state["script_sha256"]:
        state["status"] = "SCRIPT_CHANGED_DURING_RUN"
        state["homology_verified"] = False
    if sha(archive) != state["archive_sha256"]:
        state["status"] = "ARCHIVE_CHANGED_DURING_RUN"
        state["homology_verified"] = False
    save(state)

print("\n=== INDEPENDENT SYSTEM STATUS ===")
print(json.dumps(state, indent=2))

if not state["homology_verified"]:
    raise SystemExit(1)
